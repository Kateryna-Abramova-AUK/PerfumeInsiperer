# Scent Mood Operations Runbook

## 1. Local deployment

Run all commands from the `scent-mood/` directory.

```bash
docker compose up -d --build --wait
docker compose ps
```

Verify application health:

```bash
curl -fsS http://localhost:15173/api/health
```

Expected response:

```json
{"status":"up"}
```

Open the application at http://localhost:15173.

Stop the application without removing database data:

```bash
docker compose down
```

## 2. Kubernetes deployment

Prepare the multi-node cluster, node labels, namespace, and database
Secret using the [Kubernetes deployment guide](k8s/README.md).

Check the current Kubernetes context before deploying:

```bash
kubectl config current-context
kubectl get nodes
```

Set the namespace:

```bash
NS=scent-mood-ha
```

Verify that the database Secret exists:

```bash
kubectl get secret scent-mood-db -n "$NS"
```

Apply the application manifests:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/database.yaml

kubectl rollout status statefulset/scent-mood-database \
  -n "$NS" --timeout=240s

kubectl apply -f k8s/backend.yaml

kubectl rollout status deployment/scent-mood-backend \
  -n "$NS" --timeout=240s

kubectl apply -f k8s/frontend.yaml

kubectl rollout status deployment/scent-mood-frontend \
  -n "$NS" --timeout=240s
```

Do not apply `secret.example.yaml` directly. It contains example
credentials rather than a deployment-ready password.

Verify the deployment:

```bash
kubectl get deployments,statefulsets -n "$NS"
kubectl get pods -n "$NS" -o wide
kubectl get services,pvc -n "$NS"
```

Expected state:

- Two Ready frontend replicas.
- Two Ready backend replicas.
- One Ready PostgreSQL pod.
- Application replicas distributed across two workers.
- Database PVC in Bound state.

## 3. Access and health verification

In a separate terminal:

```bash
kubectl port-forward -n scent-mood-ha \
  svc/scent-mood-frontend 15184:80
```

Open http://localhost:15184.

Verify the API:

```bash
curl -fsS http://localhost:15184/api/health
```

Verify the catalog:

```bash
curl -fsS http://localhost:15184/api/catalog \
  | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))'
```

The initial catalog contains 28 fragrances.

A port-forward connection can terminate when its selected frontend
pod is replaced. Restart the port-forward if this happens.

A disconnected local port-forward does not necessarily indicate
a Kubernetes Service outage.

## 4. Application updates

The CI workflow publishes frontend and backend images to GHCR
after successful validation of a push to `main`.

Inspect the published image using its commit tag:

```bash
docker buildx imagetools inspect \
  ghcr.io/kateryna-abramova-auk/perfumeinsiperer-backend:sha-COMMIT_SHA
```

Repeat for the frontend image.

Record the currently deployed images:

```bash
kubectl get deployments -n scent-mood-ha \
  -o custom-columns='NAME:.metadata.name,IMAGE:.spec.template.spec.containers[*].image'
```

Update the image references in:

- `k8s/backend.yaml`
- `k8s/frontend.yaml`

Use the published image digests.

Validate the manifests:

```bash
kubectl apply --dry-run=server \
  -f k8s/backend.yaml \
  -f k8s/frontend.yaml
```

Deploy the backend:

```bash
kubectl apply -f k8s/backend.yaml

kubectl rollout status deployment/scent-mood-backend \
  -n scent-mood-ha --timeout=240s
```

Deploy the frontend:

```bash
kubectl apply -f k8s/frontend.yaml

kubectl rollout status deployment/scent-mood-frontend \
  -n scent-mood-ha --timeout=240s
```

Repeat health checks and integration tests after deployment.

Both application Deployments use rolling updates with:

- `maxUnavailable: 1`
- `maxSurge: 0`

This allows a replacement pod to fit on the two-worker cluster
while another replica remains available.

## 5. Configuration updates

Non-sensitive configuration is stored in `k8s/configmap.yaml`.

Database credentials are stored in the `scent-mood-db` Secret.

Apply configuration changes:

```bash
kubectl apply -f k8s/configmap.yaml
```

Environment variables sourced from a ConfigMap are read when
containers start. Restart affected workloads to load updated values.

For backend configuration:

```bash
kubectl rollout restart deployment/scent-mood-backend \
  -n scent-mood-ha

kubectl rollout status deployment/scent-mood-backend \
  -n scent-mood-ha --timeout=240s
```

For frontend configuration:

```bash
kubectl rollout restart deployment/scent-mood-frontend \
  -n scent-mood-ha

kubectl rollout status deployment/scent-mood-frontend \
  -n scent-mood-ha --timeout=240s
```

Do not change database credentials without coordinating the change
with the existing PostgreSQL database.

Changing a Kubernetes Secret alone does not update credentials
inside an already initialized PostgreSQL database.

## 6. Rollback

Before rolling back, verify that the previous application version
is compatible with the current database schema and configuration.

Inspect deployment history:

```bash
kubectl rollout history deployment/scent-mood-backend \
  -n scent-mood-ha

kubectl rollout history deployment/scent-mood-frontend \
  -n scent-mood-ha
```

For a compatible application version, restore the previous known-good
image digest in the corresponding manifest and reapply it.

Alternatively, roll back to a compatible Deployment revision:

```bash
kubectl rollout undo deployment/scent-mood-backend \
  -n scent-mood-ha
```

Monitor the rollback:

```bash
kubectl rollout status deployment/scent-mood-backend \
  -n scent-mood-ha --timeout=240s
```

Verify the deployed image:

```bash
kubectl get deployment scent-mood-backend \
  -n scent-mood-ha \
  -o jsonpath='{.spec.template.spec.containers[0].image}'

echo
```

Repeat API health, catalog, and shortlist checks.

Synchronize the repository manifests with the intended deployed
version after an operational rollback.

### Database migration considerations

Rolling back a Deployment does not reverse Flyway migrations.

Migration V004 restores the foreign key between the shortlist and
fragrance tables.

The earlier backend used a bundled nine-fragrance catalog and a
separate PostgreSQL profile. The current backend uses the database
catalog exclusively.

Rollback to the pre-V004 application has not been verified and may
introduce schema, configuration, or catalog compatibility issues.

Do not automatically roll back to that version without testing.

Database backups should be created before schema changes.
Database restoration must be treated as a separate recovery operation.

## 7. Database backup

### Docker Compose

```bash
mkdir -p "$HOME/scent-mood-backups"
chmod 700 "$HOME/scent-mood-backups"

BACKUP="$HOME/scent-mood-backups/compose-$(date +%Y%m%d-%H%M%S).dump"

docker compose exec -T database \
  sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  > "$BACKUP"

chmod 600 "$BACKUP"
```

### Kubernetes

```bash
mkdir -p "$HOME/scent-mood-backups"
chmod 700 "$HOME/scent-mood-backups"

BACKUP="$HOME/scent-mood-backups/k8s-$(date +%Y%m%d-%H%M%S).dump"

kubectl exec -n scent-mood-ha scent-mood-database-0 -- \
  sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  > "$BACKUP"

chmod 600 "$BACKUP"
```

Inspect the backup archive:

```bash
pg_restore --list "$BACKUP"
```

Backup files must remain outside the Git repository.

### Restore (Docker Compose)

Restoring replaces the whole database. Stop the backend first so it
does not hold connections or write during the restore.

```bash
docker compose stop backend

docker compose exec -T database sh -c \
  'dropdb -U "$POSTGRES_USER" "$POSTGRES_DB" && createdb -U "$POSTGRES_USER" "$POSTGRES_DB"'

docker compose exec -T database sh -c \
  'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --exit-on-error' \
  < "$BACKUP"

docker compose up -d --no-deps --wait backend
```

Restoration has been verified with a populated shortlist. After the
restore, the backend started without new migrations. All 28 active
fragrances and 4 migration records were present. The saved items were
returned through `/api/shortlist` for the original visitor cookie,
newest first. CI runs this check on the job's temporary Compose
database.

Test restoration in an isolated database before using a backup
for production recovery.

## 8. Catalog updates

Generate a validated SQL import:

```bash
ETL_DIR=$(mktemp -d)

python3 etl/catalog.py \
  --output "$ETL_DIR/catalog.json" \
  --sql-output "$ETL_DIR/catalog-import.sql"
```

Import into Docker Compose:

```bash
docker compose exec -T database \
  sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  --single-transaction -v ON_ERROR_STOP=1' \
  < "$ETL_DIR/catalog-import.sql"
```

For a Kubernetes database, after reviewing the snapshot and
creating a backup:

```bash
kubectl exec -i -n scent-mood-ha scent-mood-database-0 -- \
  sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  --single-transaction -v ON_ERROR_STOP=1' \
  < "$ETL_DIR/catalog-import.sql"
```

Verify the catalog and shortlist after importing.

The backend reads the active catalog directly from PostgreSQL.
A catalog import does not require rebuilding the application.

Repeated and modified dataset imports have been verified in
Docker Compose. The Kubernetes import command is an operational
procedure that has not yet been exercised.

## 9. Persistence verification

Run the shortlist persistence test:

```bash
python3 k8s/demo_shortlist.py \
  --context "$(kubectl config current-context)"
```

The script:

1. Saves a fragrance using a visitor cookie.
2. Records the current backend pods.
3. Restarts the backend Deployment.
4. Waits for all replacement replicas to become Ready.
5. Verifies that the original pods were replaced.
6. Checks that the saved fragrance remains available.

Expected result:

```text
PASS: Shortlist persistence verified
```

## 10. High-availability verification

Run the in-cluster measurement:

```bash
OUTPUT="/tmp/scent-mood-ha-$(date +%Y%m%d-%H%M%S)"

python3 k8s/measure.py \
  --context "$(kubectl config current-context)" \
  --output "$OUTPUT"

cat "$OUTPUT/summary.json"
```

The script sends requests through the frontend Service while
deleting one backend pod.

The output contains HTTP request results, pod placement,
replacement readiness timestamps, and failure counts.

This procedure deliberately deletes a backend pod and should
be performed in a controlled test environment.

## 11. First three troubleshooting checks

### Check 1: Context, namespace, and pod status

```bash
kubectl config current-context
kubectl get nodes
kubectl get pods -n scent-mood-ha -o wide
```

Check whether pods are Running and Ready.

### Check 2: Services and endpoints

```bash
kubectl get services -n scent-mood-ha
kubectl get endpointslices -n scent-mood-ha
```

Check that Services have available backend endpoints.

If the local browser cannot connect, verify that the port-forward
process is still running.

### Check 3: Events, logs, and storage

```bash
kubectl get events -n scent-mood-ha \
  --sort-by=.metadata.creationTimestamp

kubectl logs -n scent-mood-ha \
  -l app=scent-mood-backend \
  -c api --prefix=true --tail=100

kubectl logs -n scent-mood-ha \
  -l app=scent-mood-frontend \
  -c web --prefix=true --tail=100

kubectl logs -n scent-mood-ha scent-mood-database-0 \
  --tail=100

kubectl get pvc -n scent-mood-ha
```

For a specific failing pod:

```bash
kubectl describe pod POD_NAME -n scent-mood-ha
```

## 12. Common issues

| Issue | Possible cause | Action |
| --- | --- | --- |
| Connection refused | Port-forward terminated | Restart port-forward |
| ImagePullBackOff | Incorrect image reference or registry access | Verify image digest and registry permissions |
| Pending pod | Missing node labels, resource limits, or anti-affinity | Inspect pod events and node capacity |
| CrashLoopBackOff | Application startup failure | Inspect current and previous container logs |
| API health failure | PostgreSQL unavailable | Check database readiness, credentials, and Service |
| Flyway validation failure | Migration mismatch | Inspect migration history; do not edit applied migrations |
| Missing catalog records | Incorrect or inactive dataset | Inspect PostgreSQL and ETL input |
| PVC not Bound | Storage provisioning failure | Inspect PVC events and StorageClass |

## 13. Operational limitations

- PostgreSQL has one replica and remains a single point of failure.
- Minikube uses local storage rather than a distributed database.
- Local port-forwarding is intended for demonstration access.
- Backup and restore are verified on Docker Compose. A Kubernetes
  restore has not been rehearsed, and backups are not automated.
- Pre-V004 backend rollback compatibility has not been verified.
- Kubernetes deployment is manual after image publication.
- External API ingestion and automatic S3 synchronization are planned
  improvements.
