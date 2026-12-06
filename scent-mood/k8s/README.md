# Scent Mood — Kubernetes Deployment

## Overview

Scent Mood runs on a multi-node Minikube cluster with one control-plane
node and two worker nodes.

The frontend and backend each have two replicas distributed across
the worker nodes. PostgreSQL runs as a single StatefulSet on the
control-plane node.

The deployment demonstrates application-level high availability,
service discovery, rolling updates, configuration management,
persistent storage, and automatic pod recovery.

## Architecture

```mermaid
flowchart TD
    Browser[Browser] --> FS[Frontend Service :80]

    subgraph Worker1[Worker 01]
        F1[Frontend replica 1]
        B1[Backend replica 1]
    end

    subgraph Worker2[Worker 02]
        F2[Frontend replica 2]
        B2[Backend replica 2]
    end

    FS --> F1
    FS --> F2

    F1 --> BS[Backend Service :8080]
    F2 --> BS

    BS --> B1
    BS --> B2

    B1 --> DS[Database Service :5432]
    B2 --> DS

    subgraph ControlPlane[Control plane]
        DB[(PostgreSQL StatefulSet)]
        PVC[Persistent Volume Claim 1 Gi]
        DB --> PVC
    end

    DS --> DB
```

## Kubernetes resources

| Resource | Name | Purpose |
| --- | --- | --- |
| Namespace | scent-mood-ha | Application isolation |
| Deployment | scent-mood-frontend | Two frontend replicas |
| Deployment | scent-mood-backend | Two backend replicas |
| StatefulSet | scent-mood-database | PostgreSQL |
| Service | scent-mood-frontend | Frontend access on port 80 |
| Service | backend | Internal API access on port 8080 |
| Headless Service | database | PostgreSQL discovery on port 5432 |
| ConfigMap | scent-mood-runtime | Non-sensitive configuration |
| Secret | scent-mood-db | Database credentials |
| PVC | data-scent-mood-database-0 | Persistent database storage |

## Manifest structure

```text
k8s/
├── namespace.yaml
├── configmap.yaml
├── secret.example.yaml
├── database.yaml
├── backend.yaml
├── frontend.yaml
├── demo_shortlist.py
├── measure.py
├── evidence/
│   ├── 2026-11-28/
│   ├── 2026-12-03/
│   └── 2026-12-03-postgres/
└── README.md
```

The deployment uses standard Kubernetes YAML manifests.
Kustomize and separate environment overlays are not required.

## Node placement

Application pods use a worker node selector:

```yaml
nodeSelector:
  scent-mood.io/worker: "true"
```

Required pod anti-affinity distributes replicas of the same
application across different node hostnames.

PostgreSQL uses a dedicated database node selector:

```yaml
nodeSelector:
  scent-mood.io/database: "true"
```

This placement keeps the database on the node hosting its
local persistent storage.

## Resource allocation

| Container | CPU request | CPU limit | Memory request | Memory limit |
| --- | --- | --- | --- | --- |
| Frontend | 25m | 250m | 32Mi | 128Mi |
| Backend | 100m | 1 | 256Mi | 768Mi |
| PostgreSQL | 100m | 1 | 256Mi | 768Mi |
| Database wait init container | 25m | 200m | 32Mi | 96Mi |

Requests reserve resources for scheduling. Limits restrict
maximum resource consumption.

The frontend serves static files through Nginx and requires fewer
resources than the Java backend.

The backend and PostgreSQL receive higher memory allocations
because they execute application logic and database operations.

These allocations are suitable for the demonstration environment.
They are not based on production load testing.

## Health probes

| Workload | Startup | Readiness | Liveness |
| --- | --- | --- | --- |
| Frontend | — | HTTP `/` | HTTP `/` |
| Backend | HTTP `/api/health` | HTTP `/api/health` | TCP 8080 |
| PostgreSQL | TCP 5432 | `pg_isready` | TCP 5432 |

Readiness probes prevent unready pods from receiving normal
Service traffic. The frontend probe checks Nginx only. An API or
database outage therefore does not remove the static frontend from
service, and the pages show a retryable error for API requests.

Startup probes allow the backend and database to initialize
before normal liveness checks begin.

The backend init container waits for PostgreSQL before starting
the Spring Boot application.

## Configuration and credentials

The `scent-mood-runtime` ConfigMap stores:

- `POSTGRES_DB`
- `API_UPSTREAM`
- `SCENT_MOOD_SECURE_COOKIE`

The `scent-mood-db` Secret stores:

- `POSTGRES_USER`
- `POSTGRES_PASSWORD`

Database credentials must not be committed to Git.

The example Secret manifest is provided only as a configuration
reference.

## Deploy on a clean machine

### Prerequisites

- Docker
- Minikube
- kubectl
- Python 3
- OpenSSL
- Sufficient CPU and memory for three Minikube nodes

Run the following commands in Bash from the `scent-mood/` directory.

### 1. Create the cluster

```bash
minikube start \
  -p k8s-multinode-ha \
  --driver=docker \
  --nodes=3 \
  --cpus=2 \
  --memory=2300mb \
  --wait-timeout=5m
```

Select and verify the context:

```bash
kubectl config use-context k8s-multinode-ha

kubectl wait --for=condition=Ready \
  nodes --all --timeout=180s

kubectl get nodes
```

For an existing cluster, use its actual context rather than
assuming the profile name matches the context name.

### 2. Label the nodes

```bash
kubectl label node \
  k8s-multinode-ha-m02 \
  k8s-multinode-ha-m03 \
  scent-mood.io/worker=true --overwrite
```

```bash
kubectl label node k8s-multinode-ha \
  scent-mood.io/database=true --overwrite
```

Verify labels:

```bash
kubectl get nodes \
  -L scent-mood.io/worker,scent-mood.io/database
```

### 3. Create the namespace

```bash
kubectl apply -f k8s/namespace.yaml
```

### 4. Create the database Secret

For a new database only:

```bash
if ! kubectl get secret scent-mood-db \
  -n scent-mood-ha >/dev/null 2>&1; then

  DB_PASSWORD=$(openssl rand -hex 24)

  kubectl create secret generic scent-mood-db \
    -n scent-mood-ha \
    --from-literal=POSTGRES_USER=scent_mood \
    --from-literal=POSTGRES_PASSWORD="$DB_PASSWORD"

  unset DB_PASSWORD
fi
```

For an existing database, preserve the original Secret so that
its credentials continue to match the PostgreSQL instance.

### 5. Verify image references

The backend and frontend manifests use GHCR image references.

Ensure that they reference the intended release and that the
cluster can pull the images.

For a private registry, configure appropriate image pull
credentials before deployment.

### 6. Validate manifests

```bash
kubectl apply --dry-run=server \
  -f k8s/configmap.yaml \
  -f k8s/database.yaml \
  -f k8s/backend.yaml \
  -f k8s/frontend.yaml
```

Do not apply the entire `k8s/` directory because it contains
the example Secret manifest.

### 7. Deploy PostgreSQL

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/database.yaml

kubectl rollout status statefulset/scent-mood-database \
  -n scent-mood-ha --timeout=240s
```

### 8. Deploy the backend

```bash
kubectl apply -f k8s/backend.yaml

kubectl rollout status deployment/scent-mood-backend \
  -n scent-mood-ha --timeout=240s
```

Flyway initializes or updates the PostgreSQL schema during
backend startup.

### 9. Deploy the frontend

```bash
kubectl apply -f k8s/frontend.yaml

kubectl rollout status deployment/scent-mood-frontend \
  -n scent-mood-ha --timeout=240s
```

### 10. Verify the deployment

```bash
kubectl get nodes
kubectl get pods -n scent-mood-ha -o wide
kubectl get deployments,statefulsets -n scent-mood-ha
kubectl get services,pvc -n scent-mood-ha
```

Expected placement:

| Node | Workloads |
| --- | --- |
| k8s-multinode-ha | PostgreSQL |
| k8s-multinode-ha-m02 | One frontend and one backend |
| k8s-multinode-ha-m03 | One frontend and one backend |

All five application pods should be Running and Ready.

The PostgreSQL PVC should be Bound.

## Access the application

In a separate terminal:

```bash
kubectl port-forward -n scent-mood-ha \
  svc/scent-mood-frontend 15184:80
```

Open http://localhost:15184.

Verify health:

```bash
curl -fsS http://localhost:15184/api/health
```

Expected response:

```json
{"status":"up"}
```

## Persistent storage

PostgreSQL uses a StatefulSet with a 1 Gi ReadWriteOnce PVC.

The persistent volume stores the fragrance catalog and
visitor shortlist records.

Application pod replacement does not remove PostgreSQL data.

The persistence test verifies that saved fragrances remain
available after both backend replicas are replaced.

```bash
python3 k8s/demo_shortlist.py \
  --context "$(kubectl config current-context)"
```

Expected result:

```text
PASS: Shortlist persistence verified
```

The test verifies backend replacement persistence, not
database-node failure recovery.

## Rolling updates

Both application Deployments use the RollingUpdate strategy:

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxUnavailable: 1
    maxSurge: 0
```

With two replicas and required pod anti-affinity, this strategy
allows one pod to be replaced while another remains available.

Using zero surge avoids creating an additional pod that cannot
be scheduled on the two eligible workers.

Monitor updates using:

```bash
kubectl rollout status deployment/scent-mood-backend \
  -n scent-mood-ha --timeout=240s

kubectl rollout status deployment/scent-mood-frontend \
  -n scent-mood-ha --timeout=240s
```

See the [Operations Runbook](../Run.md) for release and rollback
procedures.

## High-availability experiment

The measurement script creates an in-cluster client and sends
requests through the frontend ClusterIP Service.

The client first verifies:

- Application HTML.
- JavaScript asset availability.
- API health.
- Expected fragrance recommendations.

It then sends recommendation requests while one backend pod
is deleted and Kubernetes creates its replacement.

Measurement configuration:

| Parameter | Value |
| --- | --- |
| Target request interval | 250 ms |
| Request timeout | 2 seconds |
| Client retries | 0 |
| Request endpoint | POST /api/recommendations |
| Failure event | Deletion of one backend pod |

Run the experiment:

```bash
OUTPUT="/tmp/scent-mood-ha-$(date +%Y%m%d-%H%M%S)"

python3 k8s/measure.py \
  --context "$(kubectl config current-context)" \
  --output "$OUTPUT"

cat "$OUTPUT/summary.json"
```

The output directory must not already exist.

The experiment does not depend on local port-forwarding.

## Recorded experiments

Four backend pod failure experiments were conducted.

| Experiment | Total requests | During recovery | Failed | Recovery time |
|---|---:|---:|---:|---:|
| Initial HA | 107 | 73 | 0 | 18.265 s |
| Infrastructure refactoring | 81 | 47 | 0 | 11.675 s |
| PostgreSQL architecture | 90 | 56 | 0 | 13.974 s |
| Published GHCR release | 88 | 55 | 0 | 13.792 s |

All 366 requests completed successfully, including 231 during backend recovery.

Recovery times represent individual experimental observations, not guaranteed recovery times or controlled performance benchmarks.

### Experiment: PostgreSQL-only architecture

Date: December 3, 2026.

The latest experiment used locally built application images
tagged `1.1.0`.

Kubernetes context: `kubernetes-admin@mk`.

The backend and frontend each had two Ready replicas.
PostgreSQL contained the expanded 28-fragrance catalog.

| Event | UTC timestamp |
| --- | --- |
| First request | 01:03:05.775 |
| Backend deletion requested | 01:03:08.933 |
| Deletion command returned | 01:03:09.126 |
| Replacement observed Ready | 01:03:22.907 |
| Last request | 01:03:28.113 |

The deleted backend pod was:

```text
scent-mood-backend-6fcf69688b-cnsbp
```

It was running on worker `k8s-multinode-ha-m03`.

The replacement pod was:

```text
scent-mood-backend-6fcf69688b-zj6z7
```

The backend on worker `k8s-multinode-ha-m02` remained unchanged.

The PostgreSQL pod and both frontend pods also remained unchanged.

| Phase | Requests | Successful | Failed |
| --- | ---: | ---: | ---: |
| Before deletion | 13 | 13 | 0 |
| During recovery | 56 | 56 | 0 |
| After recovery | 21 | 21 | 0 |
| Total | 90 | 90 | 0 |

The replacement backend became Ready after 13.974 seconds.

No failed or invalid responses were observed during the
experiment at the measurement resolution.

### Final experiment: published GHCR release

The final experiment was performed using application images published
by GitHub Actions and pinned by immutable SHA-256 digests.

Both backend and frontend deployments had two Ready replicas
distributed across two worker nodes. PostgreSQL continued running
with its existing persistent volume.

| Metric | Result |
|---|---:|
| Total HTTP requests | 88 |
| Successful HTTP requests | 88 |
| Requests before deletion | 12 |
| Requests during recovery | 55 |
| Requests after recovery | 21 |
| Failed or invalid requests | 0 |
| Replacement readiness time | 13.792 s |
| Maximum request interval | 251.0 ms |
| Maximum response latency | 234.3 ms |

All requests returned HTTP 200. The surviving backend replica
continued serving requests while Kubernetes created a replacement
on the other worker node.

No application outage was observed at the experiment's sampling
resolution. This experiment validates backend pod failure recovery,
not database or complete node failure tolerance.

Evidence:

- [HTTP request trace](evidence/2026-12-03-release/requests.csv)
- [Experiment summary](evidence/2026-12-03-release/summary.json)

Across all four recorded experiments, 366 HTTP requests completed
successfully, including 231 requests during backend recovery.

### Recorded evidence

November 28 — original architecture:

- [HTTP request trace](evidence/2026-11-28/requests.csv)
- [Experiment summary](evidence/2026-11-28/summary.json)

December 3 — infrastructure refactoring:

- [HTTP request trace](evidence/2026-12-03/requests.csv)
- [Experiment summary](evidence/2026-12-03/summary.json)

December 3 — PostgreSQL-only architecture:

- [HTTP request trace](evidence/2026-12-03-postgres/requests.csv)
- [Experiment summary](evidence/2026-12-03-postgres/summary.json)

## Integration testing

The application was tested through the Kubernetes frontend
Service using a local port-forward.

```bash
cd e2e

SCENT_MOOD_URL=http://127.0.0.1:15184 npm test

cd ..
```

Latest result:

```text
4 passed (8.6s)
```

The suite verifies:

- Mood-based recommendations and explanations.
- Catalog search and filtering.
- Responsive behavior.
- PostgreSQL catalog and shortlist integration.

The shortlist persistence test also passed after replacing
both backend replicas.

## Limitations

PostgreSQL is a single point of failure.

The database uses one StatefulSet replica and local persistent
storage on the control-plane node.

A database outage or loss of the database node may interrupt
database-backed requests.

The recorded experiments verify backend pod-failure tolerance.
They do not demonstrate:

- Complete worker-node failure tolerance.
- Database failover.
- Control-plane failover.
- Multi-region availability.
- Guaranteed zero downtime under arbitrary traffic conditions.

The Minikube cluster is intended for development and
demonstration rather than production hosting.

## Cleanup

To remove the application workloads while preserving the namespace,
Secret, and database PVC:

```bash
kubectl delete \
  -f k8s/frontend.yaml \
  -f k8s/backend.yaml \
  -f k8s/database.yaml
```

Verify that the PVC remains before relying on it for a
subsequent deployment.

To stop the Minikube profile:

```bash
minikube stop -p k8s-multinode-ha
```

Do not delete the namespace, PVC, or Minikube profile unless
permanent removal of the local environment is intended.

## Additional documentation

- [Project README](../README.md)
- [Operations Runbook](../Run.md)
