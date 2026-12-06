# Scent Mood current state

**Application baseline `9d0dd56`** · **V1 university release**

This snapshot describes the checked-in application and evidence from the preceding project review. See the [requirements](requirements.md) for target behavior and the [tracker](../project-tracker.md#foundation-sprint) for open work.

## Delivered application baseline

- [x] Illustrated, responsive React app with Home, Finder, Catalog, and Shortlist routes.
- [x] Six-mood Finder with one or two moods, optional preferred note, family, and time of day, plus up to three ranked recommendations with explanations.
- [x] 28-fragrance seed catalog, with brand and name search and combined note, family, season, and time filters.
- [x] Anonymous cookie-based shortlist with PostgreSQL persistence and save and remove operations.
- [x] PostgreSQL catalog and shortlist schema with four Flyway migrations. The Python ETL validates the curated dataset and generates transactional, repeatable SQL imports and normalized JSON snapshots.
- [x] Docker Compose stack, GitHub Actions test and GHCR publishing workflows, digest-pinned Kubernetes manifests, and operations runbook.
- [x] Terraform configuration for a private, versioned S3 bucket and a manual snapshot publishing workflow. Configuring and running the workflow requires the AWS publishing role and GitHub environment settings.
- [x] Committed Kubernetes evidence for a backend pod deletion with no failed requests in four sampled runs. The pinned release recorded 88/88 successful requests and a 13.792-second replacement. PostgreSQL is still a single instance.

The preceding review passed frontend lint and build, six Java unit tests, four Playwright tests, the ETL seed check, Compose configuration parsing, and Terraform validation. Browser tests ran in Edge against a local stack with PostgreSQL 18. A local dump restored all 28 active fragrances and four migration records, and the catalog imported twice with the same row count. The deployment stack uses PostgreSQL 17. The review did not rerun Compose or Kubernetes integration or restore populated shortlist data.

[Application README](../../README.md) · [Runbook](../../Run.md) · [Kubernetes evidence](../../k8s/README.md#recorded-experiments) · [Browser tests](../../e2e/discovery.spec.js)

## Runtime and data flow

| Layer | Current implementation |
| --- | --- |
| Browser and frontend | The React and Vite app under `scent-mood/frontend` uses routes for Home, Finder, Catalog, and Shortlist. Nginx serves the app and proxies same-origin API requests. The repository root also has an earlier static landing page with anchor navigation. |
| API | Java 21 and Spring Boot expose health, filter options, catalog search, recommendations, and shortlist operations. The Finder submits a JSON request. Matching and filtering are in Java, with PostgreSQL supplying active fragrances. |
| PostgreSQL | The deployed stack targets PostgreSQL 17. The `fragrance` table stores metadata, source URL, and active status. `shortlist_item` joins a visitor UUID to a fragrance ID and records when it was saved. Flyway migrations V001–V004 create and seed the data and establish the current foreign key. |
| Visitor identity | A one-year HttpOnly cookie links the browser to its anonymous shortlist. Saves persist through application restarts while the database and the visitor cookie are available. |
| Catalog updates | The checked-in JSON seed contains 28 fragrances across 6 brands, with 123 distinct note labels and 22 distinct accord labels. Python ETL generates an import that updates stable IDs, inserts new rows, and marks missing items inactive. A saved reference is retained in the database when a fragrance becomes inactive. |
| Delivery | Compose runs frontend, backend, and database locally. CI validates code and publishes application images to GHCR. The Kubernetes manifests pin two frontend and two backend replicas across two workers, with a single PostgreSQL StatefulSet. S3 snapshot publishing and Kubernetes deployments are manual, and loading a new snapshot into PostgreSQL is a separate import. |

The six current moods are Angelic, Joyful, Mysterious, Cozy, Candy-like, and Forest-like. Candidates are ranked by moods matched, then by score. Curated tags contribute three points per mood, distinct matching notes or accords contribute up to two points per mood, and a matching preferred note contributes two points. Family and time filter out incompatible candidates. The catalog uses exact note matching, while the Finder treats Black Cherry and Wild Cherry as matches for a Cherry preference.

[Recommendation logic](../../README.md#recommendation-logic) · [Database](../../README.md#database) · [API](../../README.md#rest-api) · [ETL](../../README.md#etl-and-catalog-updates)

## Current limitations

| Area | Observed state |
| --- | --- |
| Availability | **Fixed in the stabilization PR, not yet deployed (OPS-01).** The PR changes frontend readiness to check Nginx rather than the API, so the static frontend stays in service during an API or database outage. Verified on local Compose. The running Kubernetes release still uses the API-based probe. PostgreSQL is still a single instance. |
| Shortlist | **Fixed in the stabilization PR, not yet deployed (OPS-02, OPS-03).** Shortlist loading is serialized across tabs with Web Locks, so simultaneous first visits share one visitor, and the shortlist loads with one joined query. Without Web Locks (no secure context or an older browser), the race remains possible. Separate browsers each get their own anonymous visitor, as designed. |
| Recovery | **Verified on Compose (OPS-05).** A populated shortlist survived dump, drop, and restore and was returned for the original cookie. The PR adds this check to CI. A Kubernetes restore (OPS-07) and automated backups (OPS-08) are still open. |
| Repository entry point | **Fixed in the stabilization PR (OPS-04).** A root README points to `scent-mood/` and labels the static root landing page as a prototype. |
| Product scope | Discovery is rule-based with six moods. External data ingestion, the wider vibe taxonomy, full fragrance profiles, the library, semantic search, accounts, wardrobe, and moderation remain planned. |

[Active V1 maintenance](../project-tracker.md#e-architecture-and-technical-debt) · [Product backlog](backlog.md)
