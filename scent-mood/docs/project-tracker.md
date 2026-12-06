# Scent Mood project tracker

**Current phase 00 · Research & Product Foundation** · **Foundation Sprint: 5 of 26 complete**

## Product Foundation

| Document | Use it for |
| --- | --- |
| [Vision](product/vision.md) | Product idea, value, and principles |
| [Requirements](product/requirements.md) | Functional and non-functional requirements and acceptance checks |
| [Roadmap](product/roadmap.md) | Release phases, dependencies, and exit criteria |
| [Backlog](product/backlog.md) | Workstreams, epics, features, and delivery status |
| [Decisions](product/decisions.md) | Recorded choices, working directions, and open questions |
| [Current state](product/current-state.md) | Shipped behavior, architecture, data, and verification evidence |

The checklist below tracks the active sprint and additional V1 maintenance. A checked item has a deliverable or verification. **Partial** means part of the work exists. Add the relevant document, PR, or verification link when closing an item.

## Foundation Sprint

### A. Project foundation

- [x] **PM-01** Record the [product vision](product/vision.md) from the supplied Master Development Plan.
- [x] **PM-02** Record the initial [product requirements](product/requirements.md), including user journeys and acceptance checks. Research-dependent choices remain in the [decision log](product/decisions.md).
- [x] **PM-05 / PM-06** Record the initial [backlog](product/backlog.md) and [roadmap](product/roadmap.md). Detailed requirements, estimates, and implementation tasks remain open.
- [x] **AR-01** Audit the existing architecture, application flows, data model, and deployment configuration. See the [current state](product/current-state.md) and technical-debt items below.
- [x] **PM-BASELINE** Record the working product and verification evidence in [Current state](product/current-state.md).

### B. Data sources and rights

- [ ] **R02-01** Build an inventory of fragrance APIs and datasets with access requirements, coverage, pricing, reliability, and rate limits.
- [ ] **R06-01** Record terms for storing, displaying, attributing, and reusing data, including commercial use where applicable.
- [ ] **R02-02** Make test requests to candidate APIs and collect representative responses.
- [ ] **R02-03** Compare field coverage and completeness for brands, notes, accords, concentrations, editions, variants, and source identifiers.
- [ ] **R06-02** Evaluate product photography and decorative art sources and record image rights and attribution requirements.
- [ ] **R06-03** Identify permitted review sources and terms for storage, display, quotation, and analysis before designing ingestion.

### C. Perfumery and taxonomy

- [ ] **R01-01** Compare professional fragrance classifications and assess which terms the product should use.
- [ ] **R01-02** Define note, accord, family, sensory trait, occasion, perception, and vibe. Record overlaps with examples.
- [ ] **R01-03** Research polarizing notes, note combinations, and differences in olfactory perception.
- [ ] **R01-04** Draft the first glossary covering the terminology needed for catalog, Finder, and library.
- [ ] **R04-01** Define taxonomy rules, boundaries, aliases, and test cases for the initial 40+ vibe profiles.

### D. UX and visual foundation

- [ ] **UX-01** Audit every current page on desktop and mobile, including keyboard flow and consistency across screens. **Partial.** The project review covered routes, behavior, and one narrow-screen browser flow.
- [ ] **R03** Review Fragrantica, Parfumo, AFET, Fragrances of the World, and relevant discovery products for catalog structure, discovery patterns, and personalization.
- [ ] **UX-02** Document the visual identity and approved asset direction. **Partial.** The illustrated landing page and the direction in the [vision](product/vision.md#visual-identity) provide a starting point.
- [ ] **UX-03–UX-10** Specify the base design system, light and dark themes, ornamental and minimal modes, and fragrance atmosphere layer.
- [ ] **UX-13** Create and review Finder and Fragrance Details wireframes.

### E. Architecture and technical debt

- [ ] **OPS-01 · P0** Probe frontend readiness independently of the API. Verify that a backend or database outage leaves the static frontend reachable and that API-dependent views handle errors. See [stabilization status](#stabilization-status).
- [ ] **OPS-02 · P0** Fix concurrent first-visit cookie initialization. Verify that a save stays visible across two tabs in the same browser context. See [stabilization status](#stabilization-status).
- [ ] **OPS-04 · P0** Clarify the repository entry point so a new reader can find and run the application from the repository root. See [stabilization status](#stabilization-status).
- [ ] **AR-02** Draft the domain model once initial perfumery and source research has clarified entities, relationships, and evidence needs.
- [ ] **AR-11** Plan schema and data migration from the current catalog and shortlist, including stable IDs, existing saves, compatibility checks, and rollback.

### Other open V1 maintenance

- [ ] **OPS-03 · P1** Load the shortlist with one joined query. Verify newest-first ordering, visitor isolation, and inactive-fragrance behavior. See [stabilization status](#stabilization-status).
- [ ] **OPS-05 · P1** Run backup and restore on Docker Compose with populated shortlist data and verify it through the API using the original visitor identity. See [stabilization status](#stabilization-status).
- [ ] **OPS-06 · P1** Review CI/CD stability and add regression checks for the stabilization fixes. See [stabilization status](#stabilization-status).
- [ ] **OPS-07 · P1** Rehearse a Kubernetes backup and restore with populated shortlist data in an isolated namespace or database. Verify saves through the API using the original visitor cookie.
- [ ] **OPS-08 · P1** Automate scheduled database backups with retention and an alert on failure. Run a restore check against an automated backup.

## Stabilization status

Pull request `fix/foundation-stabilization`. A checkbox above is ticked only when the item is **fully completed**.

| Stage | Meaning |
| --- | --- |
| Implemented | The change is in the pull request. |
| Locally verified | Checked against an isolated local Docker Compose stack. |
| CI verified | The pull request's GitHub Actions run passed the checks covering it. |
| Deployed | Running in the Kubernetes cluster with the new pinned digests and verified there. See the [deployment checklist](operations/stabilization-deployment.md). |
| Fully completed | Every stage that applies is done and the pull request is merged. |

| Item | Implemented | Locally verified | CI verified | Deployed | Fully completed |
| --- | --- | --- | --- | --- | --- |
| OPS-01 Frontend readiness | Yes | Yes | Yes (Compose) | No | No |
| OPS-02 Visitor cookie race | Yes | Yes | Yes | No | No |
| OPS-03 Joined shortlist query | Yes | Yes | Yes | No | No |
| OPS-04 Repository entry point | Yes | Yes | n/a | n/a | No, awaiting merge |
| OPS-05 Compose backup and restore | Yes | Yes | Yes | n/a | No, awaiting merge |
| OPS-06 CI stability and regression checks | Yes | Yes | Yes | n/a | No, awaiting merge |
| OPS-07 Kubernetes restore rehearsal | No | No | No | No | No |
| OPS-08 Automated backups | No | No | No | No | No |

**Evidence**

- **Local Compose stack (2026-12-06).** 6 Java unit tests, frontend lint and production build, the catalog seed check, and 8 Playwright tests passed.
- **OPS-02 race test.** It failed with the lock disabled and passed 5/5 repeated runs with the lock enabled.
- **OPS-01 outages.** With the backend or database stopped, the frontend stayed healthy and `/` returned 200. `/api/health` returned 502 with the backend stopped and 500 with the database stopped.
- **OPS-03 inactive fragrances.** A fragrance marked inactive was hidden while its saved row remained, and it reappeared when reactivated.
- **OPS-05 restore.** Dump, drop, and restore returned the saved items for the original visitor cookie, with 28 active fragrances and 4 migrations.
- **CI for PR #5 (2026-12-06, commit `b010540`).** [Push run](https://github.com/Kateryna-Abramova-AUK/PerfumeInsiperer/actions/runs/47590590537) and [pull request run](https://github.com/Kateryna-Abramova-AUK/PerfumeInsiperer/actions/runs/47590634668) both passed lint, unit tests, 8/8 Playwright tests with no retries, the backup and restore check, and the API-outage check.
- **OPS-06 CI history.** All 12 runs on `main` passed and none needed a retry. The 4 failures were real defects on feature branches that later commits fixed.

**Known limitations**

- **Web Locks availability.** Web Locks exist only in secure contexts (HTTPS or `localhost`) and in current browsers. Elsewhere the app falls back to the previous unsynchronized behavior. It keeps working, as a browser test shows, but the cross-tab race remains possible there.
- **Health status code.** With the database down, `/api/health` returns 500 instead of 503 because the database check throws. Probes and nginx treat both as failures, so behavior is correct. A follow-up can return 503 explicitly.
- **A hung request blocks other tabs.** While one tab's shortlist request is pending, other tabs wait for it. Nginx's default proxy timeout of 60 s bounds the wait.
