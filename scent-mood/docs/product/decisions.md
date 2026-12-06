# Scent Mood decision log

These records capture decisions and working directions from the supplied Master Development Plan. The [PRD](requirements.md) expresses their product implications and the [roadmap](roadmap.md) sets their sequence. Record a date, rationale, and evidence when an open question is resolved.

## Recorded decisions

| ID | Decision | Rationale and consequence |
| --- | --- | --- |
| D-01 | Grow Scent Mood from the working university release into a fragrance discovery and education product. | Keep the existing Finder, catalog, and anonymous shortlist as the baseline for release regressions. |
| D-02 | Represent fragrance composition, subjective perception, and vibe as distinct levels. | A reported impression can differ from the listed notes. Keep notes, accords, sensory traits, occasions, perceptions, and vibes distinct in the model while making them usable together in the Finder. |
| D-03 | Expand to 40+ curated vibes and publish user suggestions through moderation. | Meaning, aliases, boundaries, olfactory associations, and visual profiles need consistent editorial control. |
| D-04 | Extend the botanical and ornamental visual direction across the product through a base interface, a decorative layer, and fragrance-specific atmosphere. | Shared components support light and dark themes. The user can choose ornamental or minimal presentation. |
| D-05 | Retain React and Vite, Java and Spring Boot, PostgreSQL and Flyway, and the existing Python ETL and delivery stack. | Extend the application incrementally. PostgreSQL remains the runtime source of truth, with S3-compatible storage available for snapshots and future media where appropriate. |
| D-06 | Establish an explainable rule-based baseline before adding semantic and AI capabilities. | Use judged examples to compare quality, speed, and cost. Keep explanations tied to structured signals or permitted evidence. |
| D-07 | Verify source rights and data quality before scaling ingestion. | Record provenance and distinguish permissions for data, reviews, and media. Prioritize verified records and preserve stable IDs and saved references during imports. |
| D-08 | Sequence work from foundation and research through platform and discovery, then knowledge, private beta, and later public release. | Design, research, and selected maintenance can run in parallel. Public release and potential monetization depend on rights, security, and operating readiness. |

## Working directions

| ID | Direction | Confirmation needed |
| --- | --- | --- |
| WD-01 | Design the backend as a modular monolith within a single deployment. | Define module boundaries, schema, and API contracts after the initial domain and source research. |
| WD-02 | Combine structured search with semantic retrieval if evaluation supports it. Consider pgvector as a candidate. | Use the ranked baseline and judged queries to compare retrieval quality, latency, cost, and operational complexity. |
| WD-03 | Grow the anonymous shortlist into a personal wardrobe during the beta phase. | Define authentication, session handling, moderation roles, account deletion, and how a visitor claims existing saves. |
| WD-04 | Start with infrastructure appropriate to a small private beta. | Use operational requirements to decide when additional environments, failover, and media delivery are justified. |

## Open questions

| ID | Question | Evidence or task needed |
| --- | --- | --- |
| Q-01 | Which APIs or datasets cover the canonical catalog and permit the required storage, display, attribution, and reuse? | Source inventory, sample API responses, field comparison, and documented terms. [R02 and R06](backlog.md) |
| Q-02 | Which product images, decorative assets, reviews, and educational sources can be used for each planned purpose? | Document rights and attribution separately by source and use. [R06](backlog.md) |
| Q-03 | What is the final vocabulary for families, notes, accords, variants, sensory traits, and perception? Which 40+ vibes and aliases belong in the first taxonomy? | Domain glossary, taxonomy boundaries, source examples, and editorial review. [R01 and R04](backlog.md) |
| Q-04 | How will canonical fragrance identity, source conflicts, provenance, and V1 data map to the target schema? | Domain model, ER diagram, API contracts, migration and recovery plan. [AR-02–AR-12 and DE-06–DE-10](backlog.md) |
| Q-05 | What is the final visual system for themes, ornaments, fallback assets, and fragrance profiles? | UX audit, Finder and Fragrance Details wireframes, and accessible prototypes. [UX-01–UX-17](backlog.md) |
| Q-06 | Which ranking methods, models, and storage approaches improve discovery enough to adopt? What quality, latency, and cost targets define success? | Manually judged benchmark and comparison against current rules. [R05 and AI-14](backlog.md) |
| Q-07 | Which account/session design and moderation policies fit the private beta? | Authentication and authorization design, migration of visitor saves, and publishing policy. [AR-08, BE07–BE09, and BE12](backlog.md) |
| Q-08 | What recovery, availability, security, and cost targets are needed for private beta and public release? | Recovery test with populated shortlist data, operational requirements, and [phase exit checks](roadmap.md#roadmap-and-phase-exits). |
