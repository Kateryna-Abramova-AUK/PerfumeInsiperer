"""Measure requests through the frontend ClusterIP during one backend pod deletion."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryFile
import time
from uuid import uuid4

CLIENT = """
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

base = "http://scent-mood-frontend.scent-mood-ha.svc.cluster.local"
payload = json.dumps({
    "moods": ["mysterious"], "preferredNote": "Cherry", "timeOfDay": "Evening"
}).encode()
opener = build_opener(ProxyHandler({}))

def recommend():
    request = Request(base + "/api/recommendations", data=payload,
                      headers={"Content-Type": "application/json", "Connection": "close"})
    with opener.open(request, timeout=2) as response:
        return response.status, json.load(response)

def valid(results):
    return (
        isinstance(results, list) and 1 <= len(results) <= 3
        and results[0]["fragrance"]["id"] == "lost-cherry"
        and results[0]["matchedPreferredNote"] == "Black Cherry"
        and any(match["mood"] == "Mysterious" for match in results[0]["matches"])
    )

if sys.argv[1] == "smoke":
    with opener.open(base + "/", timeout=5) as response:
        html = response.read().decode()
        assert response.status == 200 and 'id="root"' in html
    asset = re.search(r'src="(/assets/[^"]+\\.js)"', html).group(1)
    with opener.open(base + asset, timeout=5) as response:
        assert response.status == 200 and response.read(1)
    with opener.open(base + "/api/health", timeout=5) as response:
        assert json.load(response)["status"] == "up"
    status, results = recommend()
    assert status == 200 and valid(results)
    print(f"Home, JS asset, API health, and recommendations passed at {base}")
    print("Recommendations: " + ", ".join(item["fragrance"]["name"] for item in results))
else:
    writer = csv.writer(sys.stdout, lineterminator="\\n")
    writer.writerow(["timestamp_utc", "http_status", "latency_ms", "valid_result", "error"])
    stop = Path("/tmp/scent-mood-ha-stop")
    deadline = time.monotonic() + 240
    while not stop.exists() and time.monotonic() < deadline:
        stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        start = time.monotonic()
        status, success, error = "", False, ""
        try:
            status, results = recommend()
            success = status == 200 and valid(results)
            if not success:
                error = "unexpected recommendation"
        except HTTPError as failure:
            status, error = failure.code, failure.reason
            failure.close()
        except (OSError, ValueError, KeyError, TypeError) as failure:
            error = type(failure).__name__
        writer.writerow([stamp, status, round((time.monotonic() - start) * 1000, 1),
                         int(success), error])
        sys.stdout.flush()
        time.sleep(max(0, 0.25 - (time.monotonic() - start)))
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def placement(kubectl):
    pods = json.loads(kubectl("get", "pods", "-l",
        "app in (scent-mood-frontend,scent-mood-backend,scent-mood-database)", "-o", "json"))["items"]
    return sorted(({
        "app": pod["metadata"]["labels"]["app"],
        "name": pod["metadata"]["name"],
        "uid": pod["metadata"]["uid"],
        "node": pod["spec"].get("nodeName"),
        "ready": not pod["metadata"].get("deletionTimestamp") and any(
            condition["type"] == "Ready" and condition["status"] == "True"
            for condition in pod["status"].get("conditions", [])
        ),
        "images": [container["image"] for container in pod["spec"]["containers"]],
    } for pod in pods), key=lambda pod: (pod["app"], pod["name"]))


def spread(pods):
    for app in ("scent-mood-backend", "scent-mood-frontend"):
        matches = [pod for pod in pods if pod["app"] == app]
        if len(matches) != 2 or not all(pod["ready"] for pod in matches):
            return False
        if len({pod["node"] for pod in matches}) != 2:
            return False
    return True


def sample(kubectl, command, client, output, victim):
    log = output / "requests.csv"
    with log.open("w", encoding="utf-8") as requests, TemporaryFile() as errors, subprocess.Popen(
        [*command, "exec", "-i", client, "--", "python", "-u", "-", "trace"],
        stdin=subprocess.PIPE, stdout=requests, stderr=errors, text=True, encoding="utf-8",
    ) as trace:
        try:
            trace.stdin.write(CLIENT)
            trace.stdin.close()
            deadline = time.monotonic() + 45
            while len(log.read_text(encoding="utf-8").splitlines()) < 13:
                if trace.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError("The in-cluster request stream did not start")
                time.sleep(0.5)

            deletion_requested = now()
            kubectl("delete", "pod", victim["name"], "--wait=false")
            deletion_returned = now()
            deadline = time.monotonic() + 150
            while time.monotonic() < deadline:
                if trace.poll() is not None:
                    raise RuntimeError("The request stream ended before recovery")
                after = placement(kubectl)
                if spread(after) and all(pod["uid"] != victim["uid"] for pod in after):
                    recovered = now()
                    break
                time.sleep(2)
            else:
                raise RuntimeError("Replacement did not become Ready on a different worker from the survivor")
            time.sleep(5)
            kubectl("exec", client, "--", "touch", "/tmp/scent-mood-ha-stop")
            if trace.wait(timeout=15):
                raise RuntimeError("The in-cluster request stream exited unsuccessfully")
        finally:
            if trace.poll() is None:
                trace.terminate()
                trace.wait(timeout=10)
    return deletion_requested, deletion_returned, recovered, after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="k8s-multinode-ha")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    command = ["kubectl", "--context", args.context, "-n", "scent-mood-ha"]

    def kubectl(*arguments, data=None):
        result = subprocess.run([*command, *arguments], input=data, check=True,
                                capture_output=True, text=True, encoding="utf-8", timeout=195)
        return result.stdout.strip()

    before = placement(kubectl)
    if not spread(before):
        raise SystemExit("Both deployments must have two Ready pods on distinct nodes")
    victim = next(pod for pod in before if pod["app"] == "scent-mood-backend")
    args.output.mkdir(parents=True, exist_ok=False)
    client = f"ha-client-{uuid4().hex[:8]}"
    kubectl("run", client, "--image=python:3.12-alpine", "--restart=Never", "--command", "--", "sleep", "480")
    try:
        kubectl("wait", "--for=condition=Ready", f"pod/{client}", "--timeout=180s")
        smoke = kubectl("exec", "-i", client, "--", "python", "-u", "-", "smoke", data=CLIENT)
        print(smoke, flush=True)
        print(f"Measuring through frontend Service while deleting {victim['name']} on {victim['node']}", flush=True)
        requested, returned, recovered, after = sample(kubectl, command, client, args.output, victim)
    finally:
        subprocess.run([*command, "delete", "pod", client, "--ignore-not-found", "--wait=false"],
                       capture_output=True, timeout=15)

    with (args.output / "requests.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    first_and_last = (rows[0]["timestamp_utc"], rows[-1]["timestamp_utc"])
    if not first_and_last[0] < requested <= recovered < first_and_last[1]:
        raise RuntimeError("Request samples did not bracket deletion and recovery")
    statuses = Counter(row["http_status"] or "transport_error" for row in rows)
    failures = sum(row["valid_result"] != "1" for row in rows)
    phases = {"before": [], "deletion_to_recovery": [], "after": []}
    for row in rows:
        timestamp = row["timestamp_utc"]
        phase = "before" if timestamp < requested else "deletion_to_recovery" if timestamp < recovered else "after"
        phases[phase].append(row)
    timestamps = [datetime.fromisoformat(row["timestamp_utc"]) for row in rows]
    summary = {
        "context": args.context, "client_pod": client,
        "service": "http://scent-mood-frontend.scent-mood-ha.svc.cluster.local",
        "target_interval_ms": 250, "request_timeout_seconds": 2, "client_retries": 0,
        "smoke": smoke.splitlines(), "before": before, "deleted": victim,
        "deletion_requested_utc": requested, "deletion_returned_utc": returned,
        "replacement_ready_utc": recovered, "after": after,
        "first_request_utc": first_and_last[0], "last_request_utc": first_and_last[1],
        "requests": len(rows), "http_status_counts": dict(sorted(statuses.items())),
        "phases": {
            name: {"requests": len(samples), "failed": sum(row["valid_result"] != "1" for row in samples)}
            for name, samples in phases.items()
        },
        "invalid_or_failed_requests": failures,
        "longest_interval_between_requests_ms": round(max(
            (later - earlier).total_seconds() * 1000 for earlier, later in zip(timestamps, timestamps[1:])
        ), 1),
        "max_latency_ms": max(float(row["latency_ms"]) for row in rows),
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} requests, statuses={dict(statuses)}, failed or invalid={failures}")


if __name__ == "__main__":
    main()
