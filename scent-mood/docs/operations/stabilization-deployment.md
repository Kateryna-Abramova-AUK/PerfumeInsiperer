# Deploying the foundation stabilization release

This checklist takes the `fix/foundation-stabilization` changes from a merged pull request to the Kubernetes cluster. It also records the evidence that closes OPS-01 and OPS-02 in Kubernetes. Run it from the `scent-mood/` directory with `kubectl` pointed at the `k8s-multinode-ha` cluster. The general procedure is in the [runbook](../../Run.md#4-application-updates).

**Both images change.** The frontend carries the visitor-lock fix (OPS-02). The backend carries the joined shortlist query (OPS-03). The frontend readiness probe change (OPS-01) is in `k8s/frontend.yaml` and works with any frontend image.

No database migration is included. The backend reads the same schema as the current release.

## 1. Confirm the published images

After the pull request is merged, the `publish` job of the **CI and publish** workflow pushes both images tagged `sha-<merge commit>`. Confirm that the run on `main` succeeded. Then resolve the digests:

```bash
git switch main && git pull --ff-only
SHA=$(git rev-parse HEAD)
REPO=ghcr.io/kateryna-abramova-auk/perfumeinsiperer

FRONTEND_DIGEST=$(docker buildx imagetools inspect "$REPO-frontend:sha-$SHA" --format '{{.Manifest.Digest}}')
BACKEND_DIGEST=$(docker buildx imagetools inspect "$REPO-backend:sha-$SHA" --format '{{.Manifest.Digest}}')
echo "$FRONTEND_DIGEST $BACKEND_DIGEST"
```

Both values must start with `sha256:`. If either lookup fails, the publish job did not complete for that commit. Do not continue.

## 2. Pin the digests

Record what is running now, so that rollback has exact references:

```bash
kubectl get deployments -n scent-mood-ha \
  -o custom-columns='NAME:.metadata.name,IMAGE:.spec.template.spec.containers[*].image'
```

Replace the `image:` line in each manifest:

```bash
sed -i "s|image: $REPO-frontend@sha256:[0-9a-f]*|image: $REPO-frontend@$FRONTEND_DIGEST|" k8s/frontend.yaml
sed -i "s|image: $REPO-backend@sha256:[0-9a-f]*|image: $REPO-backend@$BACKEND_DIGEST|" k8s/backend.yaml
git diff k8s/
```

The diff should change exactly one line in each file. Commit it on a branch, for example `release/pin-stabilization-images`, and merge it through a pull request. The repository then records what is deployed.

## 3. Back up and deploy

Take a backup first, as described in [Database backup](../../Run.md#7-database-backup). Then deploy:

```bash
kubectl apply --dry-run=server -f k8s/backend.yaml -f k8s/frontend.yaml

kubectl apply -f k8s/backend.yaml
kubectl rollout status deployment/scent-mood-backend -n scent-mood-ha --timeout=240s

kubectl apply -f k8s/frontend.yaml
kubectl rollout status deployment/scent-mood-frontend -n scent-mood-ha --timeout=240s

kubectl get pods -n scent-mood-ha -o wide
```

All five pods should be Running and Ready, with one frontend and one backend pod on each worker.

## 4. Verify the release

In a separate terminal:

```bash
kubectl port-forward -n scent-mood-ha svc/scent-mood-frontend 15184:80
```

Then run the full browser suite against the cluster:

```bash
curl -fsS http://localhost:15184/api/health
cd e2e && SCENT_MOOD_URL=http://localhost:15184 npx playwright test && cd ..
```

All tests should pass. The suite includes:

- **Visitor cookie race (OPS-02).** `tabs opened together share one visitor, so a save is not stranded` delays the first tab's cookie response and checks that the second tab's save stays visible.
- **Fallback.** `still saves and lists the shortlist in a browser without Web Locks`.

`localhost` is a secure context, so the browser exposes Web Locks there.

## 5. Verify frontend availability during outages (OPS-01)

**Backend outage.** Scale the backend down, check the frontend, and restore it:

```bash
kubectl scale deployment/scent-mood-backend -n scent-mood-ha --replicas=0
kubectl wait --for=delete pod -l app=scent-mood-backend -n scent-mood-ha --timeout=120s
sleep 10

kubectl get pods -n scent-mood-ha -l app=scent-mood-frontend   # both READY 1/1
kubectl get endpoints scent-mood-frontend -n scent-mood-ha      # two addresses
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:15184/          # 200
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:15184/catalog   # 200
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:15184/api/health  # 502 or 503

kubectl scale deployment/scent-mood-backend -n scent-mood-ha --replicas=2
kubectl rollout status deployment/scent-mood-backend -n scent-mood-ha --timeout=240s
```

Open http://localhost:15184/shortlist while the backend is down. The page should render with "The fragrance service is unavailable" and a **Try again** button.

**Database outage.** Scaling the StatefulSet to zero keeps the persistent volume claim and its data:

```bash
kubectl scale statefulset/scent-mood-database -n scent-mood-ha --replicas=0
kubectl wait --for=delete pod/scent-mood-database-0 -n scent-mood-ha --timeout=120s
sleep 10

kubectl get pods -n scent-mood-ha -l app=scent-mood-frontend   # both READY 1/1
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:15184/          # 200
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:15184/api/health  # 5xx

kubectl scale statefulset/scent-mood-database -n scent-mood-ha --replicas=1
kubectl rollout status statefulset/scent-mood-database -n scent-mood-ha --timeout=240s
kubectl rollout status deployment/scent-mood-backend -n scent-mood-ha --timeout=240s
curl -fsS http://localhost:15184/api/health
```

Restart the port-forward if it disconnects during the outage. A dropped port-forward is not a Service outage.

## 6. Record the evidence

- Save the command output under `k8s/evidence/<date>-stabilization/`: the digests, pod listings, HTTP codes, and the Playwright summary.
- Mark OPS-01, OPS-02, and OPS-03 as **Deployed** in the [project tracker](../project-tracker.md#stabilization-status).

## Rollback

Restore the previous `image:` lines recorded in step 2, then reapply both manifests and wait for the rollouts. The previous backend image works with the current schema because this release adds no migration. To roll back only the readiness probe, set the frontend `readinessProbe.httpGet.path` back to `/api/health`.
