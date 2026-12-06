# Scent Mood

Scent Mood is a fragrance discovery application: choose a mood, get explainable
recommendations, search the catalog, and keep a shortlist.

**The application lives in [`scent-mood/`](scent-mood/).** Start with its
[README](scent-mood/README.md).

## Run it

Requires Docker with Docker Compose v2.

```bash
cd scent-mood
docker compose up -d --build --wait
```

Then open http://localhost:15173.

## Where things are

| Path | Contents |
| --- | --- |
| [`scent-mood/`](scent-mood/) | The application: React frontend, Spring Boot backend, PostgreSQL migrations, ETL, browser tests, Kubernetes manifests, Terraform |
| [`scent-mood/docs/`](scent-mood/docs/project-tracker.md) | Product documentation (vision, requirements, roadmap, backlog, decisions, current state) and the project tracker |
| [`scent-mood/Run.md`](scent-mood/Run.md) | Operations runbook: deployment, rollback, backup and restore |
| [`.github/workflows/`](.github/workflows/) | CI, image publishing, and catalog publishing |
| `index.html`, `styles.css`, `assets/` | The original static landing-page prototype. It is not the application and is kept for reference. |
