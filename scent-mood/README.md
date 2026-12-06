# Scent Mood — Find Your Scent

Scent Mood is a fragrance discovery application that helps users find
perfumes based on their mood, preferred notes, fragrance family, season,
and time of day.

The application provides explainable recommendations, a searchable
fragrance catalog, and a personal shortlist.

## Product documentation

The [Product Foundation](docs/project-tracker.md#product-foundation) links to the vision, requirements, roadmap, backlog, decisions, and current-state documentation. The tracker also records the active Foundation Sprint.

## Features

- Mood-based fragrance recommendations.
- Search by fragrance name or brand.
- Filtering by notes, family, season, and time of day.
- Explanations based on matching notes, accords, and curated mood tags.
- Persistent personal shortlist.
- Responsive interface for desktop and mobile devices.
- Independent catalog updates through an ETL pipeline.

## Architecture

The application consists of three main components:

| Component | Technology | Responsibility |
| --- | --- | --- |
| Frontend | React, JSX, Vite, Nginx | User interface and API proxy |
| Backend | Java 21, Spring Boot, Maven | REST API, filtering, recommendations |
| Database | PostgreSQL 17, Flyway | Fragrance catalog and shortlist storage |

Additional infrastructure:

- Docker and Docker Compose for local deployment.
- GitHub Actions for continuous integration and image publishing.
- GitHub Container Registry (GHCR) for application images.
- Kubernetes and Minikube for multi-node deployment.
- Terraform for AWS S3 catalog storage infrastructure.
- Python for catalog validation, transformation, and import generation.

### Application data flow

```mermaid
flowchart TD
    User[Browser] --> Frontend[React / Nginx]
    Frontend --> Backend[Spring Boot REST API]
    Backend --> Discovery[Recommendation and filtering logic]
    Backend --> Database[(PostgreSQL)]
    Dataset[Fragrance dataset] --> ETL[Python ETL]
    ETL --> SQL[Transactional SQL import]
    SQL --> Database
    ETL --> Snapshot[JSON snapshot]
    Snapshot -. Optional publishing .-> S3[AWS S3]
```

PostgreSQL is the single source of truth for the runtime catalog and
shortlist. Catalog updates do not require rebuilding or restarting
the application.

## Repository structure

```text
PerfumeInsiperer/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── publish-catalog.yml
└── scent-mood/
    ├── backend/
    ├── frontend/
    ├── database/
    │   └── migrations/
    ├── etl/
    │   ├── catalog.py
    │   └── fragrances.json
    ├── e2e/
    ├── infra/
    │   └── terraform/
    ├── k8s/
    │   ├── evidence/
    │   ├── namespace.yaml
    │   ├── configmap.yaml
    │   ├── secret.example.yaml
    │   ├── database.yaml
    │   ├── backend.yaml
    │   ├── frontend.yaml
    │   ├── demo_shortlist.py
    │   ├── measure.py
    │   └── README.md
    ├── docker-compose.yml
    ├── README.md
    └── Run.md
```

## Run locally

### Prerequisites

- Git
- Docker with Docker Compose v2

Clone the repository:

```bash
git clone https://github.com/Kateryna-Abramova-AUK/PerfumeInsiperer.git
cd PerfumeInsiperer/scent-mood
```

Build and start the application:

```bash
docker compose up -d --build --wait
```

Open:

| Resource | URL |
| --- | --- |
| Application | http://localhost:15173 |
| Fragrance finder | http://localhost:15173/finder |
| Catalog | http://localhost:15173/catalog |
| Backend health | http://localhost:18080/api/health |

Docker Compose starts the frontend, backend, and PostgreSQL database.

Flyway automatically applies database migrations and initializes the
catalog with 28 fragrances.

Both application ports bind to loopback. Copy `.env.example` to `.env`
to override local configuration values.

Check container status:

```bash
docker compose ps
```

Stop the application:

```bash
docker compose down
```

The PostgreSQL volume preserves data between restarts. Do not use
`docker compose down -v` unless you intentionally want to delete
the local database.

## Recommendation logic

The recommendation engine supports six moods:

- Angelic
- Joyful
- Mysterious
- Cozy
- Candy-like
- Forest-like

Users can select one or two moods and optionally specify a preferred
note, fragrance family, and time of day.

The scoring algorithm uses:

| Matching signal | Score |
| --- | --- |
| Curated mood tag | +3 per mood |
| Matching note or accord | +1 per unique signal, maximum +2 per mood |
| Preferred note | +2 |

Fragrances without a matching mood are excluded. Results are ranked
first by the number of matched moods and then by the total score.

The application returns up to three recommendations. It explains the
actual notes, accords, and mood tags that contributed to each result.

The Cherry preference also recognizes Black Cherry and Wild Cherry.

Example:

- Mood: Mysterious
- Preferred note: Cherry
- Time of day: Evening

Expected recommendations:

1. Lost Cherry
2. A City on Fire
3. Slow Explosions

The current implementation uses deterministic scoring rather than
machine learning or vector similarity.

## Database

PostgreSQL stores two application tables:

### fragrance

Stores fragrance metadata, including:

- Stable fragrance ID
- Name and brand
- Notes and accords
- Mood tags
- Fragrance family
- Seasons and times of day
- Source URL
- Active status

### shortlist_item

Stores fragrances saved by individual browser visitors.

The composite primary key consists of `visitor_id` and `fragrance_id`.
A foreign key references `fragrance.id`.

```mermaid
erDiagram
    FRAGRANCE ||--o{ SHORTLIST_ITEM : referenced_by
    FRAGRANCE {
        text id PK
        text name
        text brand
        text_array notes
        text_array accords
        text_array moods
        text family
        text_array seasons
        text_array times
        text source_url
        boolean active
    }
    SHORTLIST_ITEM {
        uuid visitor_id PK
        text fragrance_id PK,FK
        timestamptz saved_at
    }
```

The application identifies visitors using an HttpOnly cookie.
No user registration is required.

Flyway manages schema changes through versioned SQL migrations:

| Migration | Purpose |
| --- | --- |
| V001 | Create catalog and shortlist tables |
| V002 | Initialize the fragrance catalog |
| V003 | Historical shortlist reference adjustment |
| V004 | Restore the shortlist foreign key |

Previously applied migrations must not be edited.

## REST API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Backend and database health |
| GET | `/api/options` | Available moods and filter options |
| GET | `/api/catalog` | Search and filter fragrances |
| GET | `/api/recommendations` | Get recommendations using query parameters |
| POST | `/api/recommendations` | Get recommendations using a JSON request |
| GET | `/api/shortlist` | Load saved fragrances and initialize visitor cookie |
| PUT | `/api/shortlist/{id}` | Save a fragrance |
| DELETE | `/api/shortlist/{id}` | Remove a saved fragrance |

Example recommendation request:

```bash
curl -fsS http://localhost:15173/api/recommendations \
  -H 'Content-Type: application/json' \
  -d '{
    "moods": ["mysterious"],
    "preferredNote": "Cherry",
    "timeOfDay": "Evening"
  }'
```

Example catalog search:

```bash
curl -fsS \
  'http://localhost:15173/api/catalog?q=Glaciers'
```

The catalog supports `q`, `notes`, `family`, `season`, and `time`
parameters.

Name and brand searches are case-insensitive. Selected notes use
exact matching, and all selected notes must be present.

Year-round fragrances match any season.

## ETL and catalog updates

The initial dataset is stored in `etl/fragrances.json`.

The Python ETL script validates and normalizes fragrance records,
checks stable identifiers, and generates JSON snapshots and SQL imports.

Validate the initial dataset:

```bash
python3 etl/catalog.py --check-seed
```

Generate a snapshot and SQL import:

```bash
ETL_DIR=$(mktemp -d)

python3 etl/catalog.py \
  --output "$ETL_DIR/catalog.json" \
  --sql-output "$ETL_DIR/catalog-import.sql"
```

Import the catalog into a running local PostgreSQL database:

```bash
docker compose exec -T database \
  sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  --single-transaction -v ON_ERROR_STOP=1' \
  < "$ETL_DIR/catalog-import.sql"
```

The import:

- Updates existing fragrances using stable IDs.
- Inserts new fragrances.
- Marks missing fragrances as inactive instead of deleting them.
- Preserves existing shortlist references.
- Runs within a single database transaction.

Inactive fragrances are excluded from the active catalog and
recommendations. Their database records and shortlist references
remain preserved.

Repeated imports and dynamic catalog updates have been tested
successfully. A modified fragrance became available through the API
without replacing the backend container.

The `--check-seed` option checks the initial dataset against V002.
Future catalog snapshots can be validated using `--input` without
modifying historical migrations.

## Development and testing

Development prerequisites:

- Java 21
- Maven
- Node.js 24
- Python 3

### Backend tests

```bash
cd backend
mvn -B -ntp clean test
cd ..
```

### Frontend development

```bash
cd frontend
npm ci
npm run lint
npm run build
```

To use the running Compose backend during frontend development:

```bash
API_PROXY_TARGET=http://localhost:18080 npm run dev
```

### End-to-end tests

Start Docker Compose before running the tests.

```bash
cd e2e
npm ci
npx playwright install --with-deps chromium
npm test
cd ..
```

The Playwright suite covers recommendations, catalog filtering,
responsive behavior, shortlist operations and ordering, two tabs
opening the shortlist at the same time, browsers without Web Locks,
behavior while the API is unavailable, and PostgreSQL catalog
integration.

Latest local verification:

| Check | Result |
| --- | --- |
| Java unit tests | 6 passed |
| Playwright against Docker Compose | 8 passed |
| Playwright against Kubernetes | 4 passed (earlier release; the new tests have not yet run against the cluster) |
| Backup and restore with a populated shortlist | Passed |
| Frontend lint | Passed |
| Production frontend build | Passed |
| npm audit | 0 reported vulnerabilities |
| ETL validation | 28 fragrances |

The illustrated landing page uses local WebP artwork and bundled
typefaces. Font licenses are available in `frontend/public/assets/`.

## CI/CD

The `.github/workflows/ci.yml` workflow runs on pushes and pull requests.

```mermaid
flowchart TD
    Git[Push or pull request] --> Lint[Frontend lint]
    Git --> Unit[Backend unit tests]
    Lint --> Integration[Compose build and integration tests]
    Unit --> Integration
    Integration --> Condition{Push to main?}
    Condition -->|Yes| Publish[Publish images to GHCR]
    Condition -->|No| Complete[Validation complete]
```

The integration stage performs:

- ETL seed validation.
- Docker Compose build and startup.
- Playwright tests against PostgreSQL.
- Nginx non-root and API proxy verification.
- Shortlist persistence verification after backend replacement.
- Backup and restore of a populated shortlist, checked through the API
  with the original visitor cookie.
- Frontend health and static pages while the backend is stopped.

Maven and Playwright test reports are uploaded as workflow artifacts.
Failure logs are collected before the test environment is removed.

Successful pushes to `main` publish frontend and backend images
to GHCR using `sha-<full-commit-sha>` tags.

Published image digests are used in Kubernetes manifests to identify
specific container images.

Image publication is automated. Kubernetes deployment remains an
explicit operational step.

## Kubernetes and high availability

The application runs on a local multi-node Kubernetes cluster
with one control-plane node and two worker nodes.

The deployment includes:

- Two frontend replicas.
- Two backend replicas.
- A PostgreSQL StatefulSet with a 1 Gi persistent volume.
- Kubernetes Services for internal communication.
- ConfigMap and Secret resources.
- Startup, readiness, and liveness probes.
- CPU and memory requests and limits.
- Pod anti-affinity to distribute application replicas across workers.
- Rolling updates with one unavailable replica at a time.

Frontend and backend images are published to GitHub Container
Registry by GitHub Actions and pinned by SHA-256 digests in
the Kubernetes manifests.

### High-availability results

Four backend pod failure experiments were conducted during
the development and infrastructure refactoring process.

| Experiment | Successful requests | During recovery | Recovery time |
|---|---:|---:|---:|
| Initial HA | 107/107 | 73 | 18.265 s |
| Infrastructure refactoring | 81/81 | 47 | 11.675 s |
| PostgreSQL architecture | 90/90 | 56 | 13.974 s |
| Published GHCR release | 88/88 | 55 | 13.792 s |

Across all experiments, 366 requests completed successfully,
including 231 requests during backend recovery.

The final experiment recorded:

- Zero failed or invalid requests.
- Maximum response latency of 234.3 ms.
- Maximum interval between requests of 251.0 ms.
- Successful backend replacement after 13.792 seconds.

No application outage was observed at the sampling resolution
of these experiments.

PostgreSQL remains a single point of failure. The experiments
demonstrate application-layer resilience to backend pod deletion,
not complete infrastructure or database high availability.

See [Kubernetes documentation](k8s/README.md)
for deployment instructions and recorded evidence.

See [Operations Runbook](Run.md) for deployment, rollback,
backup, and troubleshooting procedures.

## Infrastructure as Code

The Terraform configuration in `infra/terraform/` defines AWS
infrastructure for catalog snapshot storage.

It includes:

- Private S3 bucket.
- Object versioning.
- Server-side encryption.
- Public access blocking.
- TLS-only access policy.
- Bucket ownership controls.
- Restricted catalog publisher IAM policy.

Example:

```bash
cd infra/terraform

terraform init
terraform validate

terraform plan \
  -var="aws_region=us-east-1" \
  -var="catalog_bucket_name=YOUR_UNIQUE_BUCKET_NAME"
```

Use the same variables for `terraform apply` and `terraform destroy`.

The Terraform lifecycle has been tested through provisioning,
a subsequent no-change plan, and resource destruction.

The infrastructure does not provision the Kubernetes cluster.
Minikube is managed separately.

## Catalog publishing to S3

The manual `publish-catalog.yml` workflow validates the dataset
and uploads `catalog/latest.json` to the versioned S3 bucket.

To enable publishing:

1. Provision the Terraform infrastructure.
2. Configure a GitHub OIDC IAM role.
3. Attach the generated publisher policy to that role.
4. Restrict the role trust to this repository's
   `catalog-publishing` environment.
5. Configure the following GitHub environment variables:

   - `AWS_REGION`
   - `CATALOG_BUCKET`
   - `CATALOG_PUBLISH_ROLE_ARN`

The IAM role must be configured separately.

S3 retains previous object versions. An authorized operator can
retrieve a selected snapshot and generate a transactional SQL import
using `etl/catalog.py --input`.

Automatic S3-to-PostgreSQL synchronization is not implemented.

## Limitations and future development

Current limitations:

- Small curated fragrance dataset.
- Rule-based recommendation engine.
- Single PostgreSQL instance.
- Anonymous browser-based shortlist.
- Manual Kubernetes deployment and catalog import.
- External fragrance API integration is not implemented.

Planned improvements:

- Integration with an external fragrance data provider.
- Automated catalog extraction and normalization.
- Versioned dataset publishing and controlled database imports.
- Feature-vector representations of fragrance metadata.
- Cosine similarity for fragrance recommendations.
- Evaluation of PostgreSQL with pgvector for larger datasets.
- Improved personalization.
- Database replication and automated backups.

## Project context

Developed as an individual final project for SDT 316 —
Cloud and DevOps Fundamentals at American University Kyiv.

The project demonstrates containerization, continuous integration,
Infrastructure as Code, Kubernetes orchestration, persistent storage,
application-level high availability, and operational verification.
