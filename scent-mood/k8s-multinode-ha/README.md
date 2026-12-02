# Multi-node Minikube failover

The `k8s-multinode-ha` profile has one control-plane node and two workers. Each worker runs one frontend pod and one backend pod. Required pod anti-affinity uses the node hostname, and the worker selector keeps application pods off the control plane. The overlay pins the two GHCR image digests published by the green `main` run for `d4c30e0`. [GitHub Actions run 46191142817](https://github.com/Kateryna-Abramova-AUK/PerfumeInsiperer/actions/runs/46191142817)

The generated `scent-mood-runtime` ConfigMap holds non-sensitive settings. The `scent-mood-db` Secret supplies the database username and password. The frontend, API, and database have readiness and liveness probes and CPU and memory requests and limits. For a future rolling update, the overlay permits one unavailable pod and zero surge pods so a replacement can fit on the two workers.

**PostgreSQL is a single point of failure.** One StatefulSet pod uses a 1 Gi PVC and is pinned to the control-plane node that hosts the Minikube storage. A database outage or loss of that node can interrupt database-backed requests. This drill deletes one backend pod and measures application-layer availability during that event.

## Reproduce

Run from `scent-mood/` in PowerShell. Use a separate kubeconfig to preserve the current demo context. The profile requires Docker with room for three additional Minikube nodes. If Minikube uses a custom `MINIKUBE_HOME`, keep that setting when creating the new profile.

```powershell
$env:KUBECONFIG = Join-Path $env:TEMP 'scent-mood-kubeconfig-ha'
minikube start -p k8s-multinode-ha --driver=docker --nodes=3 --cpus=2 --memory=2300mb --wait-timeout=5m
$cluster = @('--context', 'k8s-multinode-ha')
$demo = $cluster + @('-n', 'scent-mood-ha')
kubectl @cluster wait --for=condition=Ready nodes --all --timeout=180s
kubectl @cluster label node k8s-multinode-ha-m02 k8s-multinode-ha-m03 scent-mood.io/worker=true --overwrite
kubectl @cluster label node k8s-multinode-ha scent-mood.io/database=true --overwrite
kubectl @cluster create namespace scent-mood-ha
@{
  apiVersion = 'v1'
  kind = 'Secret'
  metadata = @{ name = 'scent-mood-db' }
  stringData = @{
    POSTGRES_USER = 'scent_mood'
    POSTGRES_PASSWORD = [Guid]::NewGuid().ToString('N')
  }
} | ConvertTo-Json -Compress | kubectl @demo create -f -
kubectl @demo apply --dry-run=server -k k8s-multinode-ha
kubectl @demo apply -k k8s-multinode-ha
kubectl @demo rollout status statefulset/scent-mood-database --timeout=240s
kubectl @demo rollout status deployment/scent-mood-backend --timeout=240s
kubectl @demo rollout status deployment/scent-mood-frontend --timeout=240s
kubectl @cluster get nodes
kubectl @demo get pods,pvc -o wide
python k8s-multinode-ha/measure.py --context k8s-multinode-ha --output (Join-Path $env:TEMP ('scent-mood-ha-' + [Guid]::NewGuid().ToString('N')))
kubectl @demo get pods,pvc -o wide
```

On a repeat run, keep the existing Secret so its credentials still match the database on the PVC. The measurement script checks the site HTML, its JavaScript asset, API health, and the Mysterious + Cherry + Evening results through the frontend ClusterIP Service before it deletes a pod. The in-cluster client samples that same Service path throughout deletion and recovery.

## Recorded run on 2026-11-28

Minikube v1.39.0 brought up three Ready Kubernetes v1.37.0 nodes. The server-side dry run and all three workload rollouts succeeded. The original `scent-mood-demo` profile still reported both deployments and its database Ready. On the new profile, `data-scent-mood-database-0` was Bound with 1 Gi in storage class `standard`.

| Node | Before deletion | After replacement |
| --- | --- | --- |
| `k8s-multinode-ha` | `scent-mood-database-0` | Same database pod |
| `k8s-multinode-ha-m02` | Backend `55dc49564b-nvnv2`, frontend `b6b656547-7z95c` | Backend `55dc49564b-zpgc2`, same frontend |
| `k8s-multinode-ha-m03` | Backend `55dc49564b-rwz9h`, frontend `b6b656547-k6z8z` | Same backend and frontend |

From its own pod, the client verified that the frontend Service served the page and its JavaScript asset, API health was up, and recommendations returned Lost Cherry, A City on Fire, and Slow Explosions. It sampled `POST /api/recommendations` through the same ClusterIP Service every 250 ms, with a 2-second timeout and zero client retries. The harness issued `kubectl delete pod scent-mood-backend-55dc49564b-nvnv2 --wait=false` in `scent-mood-ha`.

| Phase | Requests | HTTP 200 with valid results | Failed or invalid |
| --- | ---: | ---: | ---: |
| Before deletion | 13 | 13 | 0 |
| Deletion to observed replacement readiness | 73 | 73 | 0 |
| After observed readiness | 21 | 21 | 0 |
| Total | 107 | 107 | 0 |

The request trace spans `21:35:57.266` to `21:36:23.935` UTC. Deletion was requested at `21:36:00.449` UTC, and the replacement was observed Ready at `21:36:18.714` UTC, 18.265 seconds later. The longest gap between samples was 380.0 ms and the highest request latency was 380.2 ms. No failed responses or interruption were observed at this sampling resolution.

After the drill, the existing Edge Playwright test passed through a separate local forward to `service/scent-mood-frontend` on port `15184`. With `SCENT_MOOD_URL=http://127.0.0.1:15184` and `SCENT_MOOD_BROWSER=msedge`, `npm exec -- playwright test -g 'posts Mysterious' --workers=1` in `e2e/` verified the recommendation explanation and shortlist reload in the browser.

[Timestamped HTTP request log](evidence/requests.csv) · [Machine-readable summary and full pod placement](evidence/summary.json)
