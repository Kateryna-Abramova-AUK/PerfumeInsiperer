# Scent Mood Operations Runbook

## Deploy

Use the HA README to prepare the multi-node Minikube profile,
label its nodes, and create the `scent-mood-ha` namespace and
database Secret. Run the following from the `scent-mood` directory.

```bash
kubectl --context k8s-multinode-ha apply -k k8s-multinode-ha
kubectl --context k8s-multinode-ha -n scent-mood-ha get pods,svc,pvc
```

Check that both frontend and both backend Pods are Ready and that
the PostgreSQL PVC is Bound. Forward the frontend Service in one
terminal and run the health check in another.

```bash
kubectl --context k8s-multinode-ha -n scent-mood-ha port-forward \
  svc/scent-mood-frontend 15184:80
```

```bash
curl -fsS http://localhost:15184/api/health
```

Expected result: `{"status":"up"}`.

## Roll back

Restore the previous known-good image digest in the HA overlay and
reapply the overlay using the deploy command above. Check rollout
status for the affected Deployment, confirm the restored image
digest, and repeat the health check. For a backend rollback:

```bash
kubectl --context k8s-multinode-ha -n scent-mood-ha \
  rollout status deployment/scent-mood-backend
kubectl --context k8s-multinode-ha -n scent-mood-ha \
  describe deployment scent-mood-backend
```

## First three checks when something fails

1. Check the context and namespace, then use `kubectl get pods -o wide`
   to see which Pods are Ready and where they are running.
2. If the site does not respond, check the frontend and backend Services
   and use `kubectl get endpointslices` to see whether they have endpoints.
3. Use `kubectl describe pod` and `kubectl logs` to inspect events and
   errors. For a database issue, check PostgreSQL readiness and PVC status,
   then compare the backend and database log timestamps.