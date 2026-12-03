"""Verify shortlist persistence after backend pod replacement."""

import argparse
from contextlib import contextmanager
from http.cookiejar import CookieJar
import json
import subprocess
from tempfile import TemporaryFile
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener


DEPLOYMENT = "deployment/scent-mood-backend"
FRAGRANCE_ID = "lost-cherry"


@contextmanager
def port_forward(kubectl, port, opener):
    base = f"http://127.0.0.1:{port}/api"

    with TemporaryFile() as log, subprocess.Popen(
        [
            *kubectl, "port-forward",
            "service/scent-mood-frontend",
            f"{port}:80",
            "--address", "127.0.0.1"
        ],
        stdout=log,
        stderr=log,
    ) as process:
        try:
            deadline = time.monotonic() + 45

            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError("Port-forward stopped")

                try:
                    with opener.open(f"{base}/health", timeout=3) as response:
                        response.read()
                        break
                except (URLError, TimeoutError):
                    time.sleep(0.5)
            else:
                raise RuntimeError("Timed out waiting for the API")

            yield base

        except Exception:
            log.seek(max(0, log.tell() - 1400))
            diagnostics = log.read().decode(errors="replace").strip()

            if diagnostics:
                print(diagnostics, flush=True)

            raise

        finally:
            if process.poll() is None:
                process.terminate()

                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def backend_pods(kubectl):
    deployment = json.loads(subprocess.check_output(
        [*kubectl, "get", DEPLOYMENT, "-o", "json"],
        text=True
    ))

    expected = deployment["spec"].get("replicas", 1)

    raw = subprocess.check_output(
        [
            *kubectl, "get", "pods",
            "-l", "app=scent-mood-backend",
            "-o", "json"
        ],
        text=True
    )

    pods = [
        item["metadata"]
        for item in json.loads(raw)["items"]
        if not item["metadata"].get("deletionTimestamp")
        and any(
            condition["type"] == "Ready"
            and condition["status"] == "True"
            for condition in item["status"].get("conditions", [])
        )
    ]

    if expected < 1 or len(pods) != expected:
        raise RuntimeError(
            f"Expected {expected} ready API pods, found {len(pods)}"
        )

    return {pod["uid"]: pod["name"] for pod in pods}


def saved_names(opener, base):
    for attempt in range(3):
        try:
            with opener.open(f"{base}/shortlist", timeout=10) as response:
                return {
                    item["id"]: item["name"]
                    for item in json.load(response)
                }

        except (URLError, TimeoutError) as failure:
            if attempt == 2 or (
                isinstance(failure, HTTPError) and failure.code < 500
            ):
                raise

            time.sleep(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", required=True)
    parser.add_argument("--namespace", default="scent-mood-ha")
    parser.add_argument("--local-port", type=int, default=18890)
    args = parser.parse_args()

    kubectl = [
        "kubectl",
        "--context", args.context,
        "--namespace", args.namespace
    ]

    opener = build_opener(
        ProxyHandler({}),
        HTTPCookieProcessor(CookieJar())
    )

    before = backend_pods(kubectl)

    print(f"Ready backend replicas: {len(before)}", flush=True)
    print("Backend pods before restart:", flush=True)

    for name in before.values():
        print(f"  {name}", flush=True)

    with port_forward(kubectl, args.local_port, opener) as base:

        if saved_names(opener, base):
            raise RuntimeError("Expected a new visitor with an empty shortlist")

        with opener.open(
            Request(f"{base}/shortlist/{FRAGRANCE_ID}", method="PUT"),
            timeout=15
        ) as response:
            if response.status != 204:
                raise RuntimeError(
                    f"Unexpected save status: {response.status}"
                )

        saved = saved_names(opener, base).get(FRAGRANCE_ID)

        if not saved:
            raise RuntimeError("Fragrance was not saved")

        print(f"Saved {saved}", flush=True)

        subprocess.run(
            [*kubectl, "rollout", "restart", DEPLOYMENT],
            check=True
        )

        subprocess.run(
            [*kubectl, "rollout", "status", DEPLOYMENT, "--timeout=180s"],
            check=True
        )

        after = backend_pods(kubectl)

        print("Backend pods after restart:", flush=True)

        for name in after.values():
            print(f"  {name}", flush=True)

        if len(before) != len(after):
            raise RuntimeError("Backend replica count changed")

        if before.keys() & after.keys():
            raise RuntimeError("Some original backend pods were not replaced")

        if saved_names(opener, base).get(FRAGRANCE_ID) != saved:
            raise RuntimeError("Fragrance disappeared after pod replacement")

    print(f"All {len(before)} original backend pods were replaced")
    print(f"{saved} is still saved")
    print("PASS: Shortlist persistence verified")


if __name__ == "__main__":
    main()
