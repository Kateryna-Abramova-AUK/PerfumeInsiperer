# Scent Mood product backlog

This backlog preserves the Master Development Plan?s workstreams, epics, features, and task IDs. See the [tracker](../project-tracker.md#foundation-sprint) for the active sprint and V1 maintenance, the [PRD](requirements.md) for acceptance checks, and the [roadmap](roadmap.md) for delivery order. P0, P1, and P2 reflect the original planning priorities.

## Workstream backlog

The 12 workstreams run in parallel where dependencies allow. Status here applies to each workstream deliverable. A sprint item can be complete while its larger deliverable remains partial.

### WS01 Product Management · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| PM-01 | Done | Product vision and guiding principles. |
| PM-02 | Done | Initial PRD covering functional and non-functional requirements. [Requirements](requirements.md) |
| PM-03 | Partial | Define and validate the audiences. The vision records the initial beginner, enthusiast, and experienced-user segments. |
| PM-04 | Partial | Document end-to-end journeys, including discovery, learning, and saving. The vision captures the initial scenarios. |
| PM-05 | Partial | This backlog records the original workstreams, epics, and features. Break prioritized items into verifiable implementation tasks. |
| PM-06 | Partial | The [roadmap](roadmap.md) records phases and exit criteria. Confirm detailed release scope as research progresses. |
| PM-07 | Done | Initial decision log with recorded choices, working directions, and open questions. [Decision log](decisions.md) |
| PM-08 | Open | Record licensing, technical, and financial risks. |

### WS02 Research & Legal · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| R01 | Open | Study family classifications, notes and materials, note aliases, accords, concentrations (EDT, EDP, Parfum, Extrait), flankers, editions, reformulations, individual perception, polarizing notes, note combinations, longevity, sillage, projection, and similarity. Produce a structured domain reference. |
| R02 | Open | Compare fragrance APIs and datasets on size and variety, completeness, note pyramids, accords, variants, review access, image access and rights, price and free-tier limits, licenses and storage terms, commercial reuse, reliability and freshness, format, docs, and rate limits. Use real sample calls. |
| R03 | Open | Study catalog, notes, accords, community, and reviews in Fragrantica. Study collections, ratings, and similarity in Parfumo, image- and vibe-led discovery in AFET, and family classification in Fragrances of the World. Include relevant discovery and personalization products outside perfume. |
| R04 | Open | Define the 40+ initial vibes, aliases, descriptions, boundaries, overlaps, and links to olfactory traits. |
| R05 | Open | Compare rules, weighted scoring, embeddings, hybrid search, natural-language interpretation, sentiment and perception extraction, deduplication, entity resolution, and fragrance similarity. Compare quality, speed, and cost for local and cloud models. |
| R06 | Open | Review permissions for databases, reviews, bottle photography, decorative art, AI-generated content, trademarks, and educational material. Record source terms and reuse decisions alongside research results. |

Keep the research repository current with source references, representative responses, comparisons, findings, and decisions on use.

### WS03 Data Engineering · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| DE-01 | Open | Build a connector for each selected source. |
| DE-02 | Open | Define raw source storage. |
| DE-03 | Partial | Extend curated seed validation to external imports. |
| DE-04 | Open | Normalize brands. |
| DE-05 | Partial | Extend current note normalization to a note and accord vocabulary with aliases. |
| DE-06 | Open | Normalize concentrations and variants. |
| DE-07 | Partial | Extend seed duplicate checks to cross-source duplicate detection. |
| DE-08 | Open | Resolve source records to canonical entities. |
| DE-09 | Open | Resolve conflicting source values without losing evidence. |
| DE-10 | Open | Track data provenance and licenses. |
| DE-11 | Open | Ingest image metadata and link it to usage rights. |
| DE-12 | Open | Implement incremental imports. |
| DE-13 | Open | Produce data quality reports. |
| DE-14 | Open | Ingest reviews after securing permitted sources. |
| DE-15 | Open | Build the AI enrichment pipeline. |
| DE-16 | Open | Schedule synchronization. |
| DE-17 | Partial | Build import rollback and recovery on the transactional, repeatable import already in place. |

### WS04 System Architecture · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| AR-01 | Done | Audit current architecture and code. |
| AR-02 | Open | Produce the domain model. |
| AR-03 | Open | Draw the conceptual ER diagram. |
| AR-04 | Open | Define the logical data model. |
| AR-05 | Open | Design the physical schema. |
| AR-06 | Open | Define backend module boundaries. |
| AR-07 | Open | Agree API contracts and document them in OpenAPI. |
| AR-08 | Open | Design authentication and authorization. |
| AR-09 | Open | Design media storage and serving. |
| AR-10 | Open | Design AI integration. |
| AR-11 | Open | Plan database and data migration. |
| AR-12 | Open | Record architecture decisions. |

### WS05 UX/UI & Design System · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| UX-01 | Partial | Audit the current frontend across pages, devices, and keyboard flows. |
| UX-02 | Partial | Document the brand identity. |
| UX-03 | Open | Define the color system. |
| UX-04 | Open | Define the typography system. |
| UX-05 | Open | Define shared layout and spacing. |
| UX-06 | Open | Build the base component library. |
| UX-07 | Open | Design light and dark themes. |
| UX-08 | Open | Design ornamental and minimal modes. |
| UX-09 | Open | Define the vibe visual system. |
| UX-10 | Open | Create a botanicals and decorative asset library. |
| UX-11 | Open | Define information architecture. |
| UX-12 | Open | Map and validate user flows. |
| UX-13 | Open | Create page wireframes. |
| UX-14 | Open | Create high-fidelity prototypes. |
| UX-15 | Partial | Extend responsive design across the planned screens. |
| UX-16 | Partial | Extend existing accessibility work and verify it across the product. |
| UX-17 | Open | Conduct usability testing. |

| Design priority | Screens |
| --- | --- |
| P0 | Home, Discover and Finder, Search Results, Fragrance Details, Catalog, Vibe Explorer |
| P1 | Vibe Details, Suggest a Vibe, Olfactory Library, Family Details, Accord Details, Note Details, Scent Wardrobe, Admin Dashboard, Settings |
| P2 | Brand Details, Fragrance Comparison, User Profile, Scent Identity |

The supplied plan includes Areté: Perfume Stories, Plant Atelier, Perfume E-commerce Website Design (3), and the OpenAI Developers Showcase as visual references, alongside the competitor research candidates. Treat these as starting points for the design study.

### WS06 Frontend Engineering · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| FE-01 | Partial | Extend existing routing, layouts, state, API client, and error handling for V2. |
| FE-02 | Open | Implement shared tokens, components, typography, and themes. |
| FE-03 | Open | Implement ornaments, lace, frames, and decoration controls. |
| FE-04 | Open | Implement atmosphere cards, palettes, botanicals, and moodboards. |
| FE-05 | Partial | Extend Home's discovery entry points with curated collections. |
| FE-06 | Partial | Extend Finder with vibe selection, free text, and refinements. |
| FE-07 | Partial | Extend current ranked results and explanations with comparison and filters. |
| FE-08 | Partial | Add catalog pagination and sorting to current search and filtering. |
| FE-09 | Open | Build Fragrance Details with composition, perception, vibes, and insights. |
| FE-10 | Open | Build Vibe Explorer with groups, cards, details, and related vibes. |
| FE-11 | Open | Build the Olfactory Library and educational pages. |
| FE-12 | Open | Build vibe suggestion form, validation, and confirmation. |
| FE-13 | Partial | Evolve the shortlist into a wardrobe with collections and preferences. |
| FE-14 | Open | Build admin moderation, catalog management, and data quality views. |
| FE-15 | Open | Build theme, decoration, and account settings. |
| FE-16 | Open | Build comparison, alternatives, and dupes views. |
| FE-17 | Partial | Build on current responsive and keyboard behavior with contrast checks, lazy loading, and broader performance validation. |

### WS07 Backend Engineering · P0

| ID | Status | Deliverable |
| --- | --- | --- |
| BE01 · P0 | Partial | Catalog management. Add brands, fragrance lines, variants and concentrations, CRUD, pagination, sorting, and provenance. Search and filters exist. |
| BE02 · P0 | Open | Olfactory knowledge. Model families, notes and aliases, accords, combinations, polarizing insights, and fragrance relationships. |
| BE03 · P0 | Partial | Vibe management. Evolve existing mood tags into a taxonomy with categories, aliases, related vibes, fragrance mappings, visual profiles, and publishing. |
| BE04 · P0 | Partial | Discovery engine. Extend structured filters, mood scoring, and explanations with vibes, excluded notes, and sensory preferences. |
| BE05 · P0 | Open | Fragrance profile. Aggregate composition, perception, vibes, source information, and related fragrances. |
| BE06 · P1 | Open | Media management. Asset metadata, storage, license validation, moodboard assignments, botanical motifs, and fallbacks. |
| BE07 · P1 | Partial | Authentication and authorization. The anonymous visitor cookie exists. Add user and admin authentication, roles, sessions, and account and data deletion. |
| BE08 · P1 | Open | Vibe suggestions. Submission, validation, duplicate handling, moderation states, edits, approval, merges, and rejection reasons. |
| BE09 · P1 | Open | Administration. Admin APIs, catalog editing, moderation queues, data quality, AI output review, and audit logs. |
| BE10 · P1 | Open | Perception management. Review model, extracted signals, conflicting perceptions, evidence and confidence, publication, and feedback. |
| BE11 · P1 | Open | Knowledge library. Articles and family, note, and accord details with references, sources, and publication workflow. |
| BE12 · P1 | Partial | Wardrobe and preferences. Build on saved fragrances with owned and wishlist collections, likes and dislikes, visitor-to-account migration, and preferences. |
| BE13 · P2 | Open | Similarity and dupes across composition, perception, and vibe, including community comparisons and affordable alternatives. |
| BE14 · P2 | Open | Personalization. Scent Identity, preference learning, discovery history, personalized ranking, and feedback. |

### WS08 AI & Recommendation · P0/P1

| ID | Status | Deliverable |
| --- | --- | --- |
| AI-01 | Open | Interpret free text into structured positive and negative preferences. |
| AI-02 | Open | Search semantically for metaphors and associations. |
| AI-03 | Open | Combine structured and semantic signals in hybrid ranking. |
| AI-04 | Open | Propose fragrance-to-vibe classifications. |
| AI-05 | Open | Extract impressions from permitted reviews. |
| AI-06 | Open | Aggregate and surface conflicting perceptions. |
| AI-07 | Open | Generate evidence-backed description drafts. |
| AI-08 | Partial | Extend existing rule-based explanations to semantic recommendations. |
| AI-09 | Open | Identify possible duplicate fragrance records. |
| AI-10 | Open | Assist moderation of vibe suggestions. |
| AI-11 | Open | Find similar fragrances. |
| AI-12 | Later | Interpret images and moodboards as vibe profiles. |
| AI-13 | Later | Interpret music associations as vibe profiles. |
| AI-14 | Open | Build the evaluation framework and compare against current rules. |

### WS09 Content & Knowledge · P0/P1

| ID | Status | Deliverable |
| --- | --- | --- |
| C01 | Open | Publish the encyclopedia of 40+ curated vibes. |
| C02 | Open | Write perfumery fundamentals. |
| C03 | Open | Write fragrance family guides. |
| C04 | Open | Build the accord library. |
| C05 | Open | Build the note encyclopedia. |
| C06 | Open | Describe note combinations and possible effects. |
| C07 | Open | Write insights on polarizing notes. |
| C08 | Open | Write atmospheric fragrance narratives. |
| C09 | Partial | Extend the current illustrations into a visuals collection with ornaments and moodboards. |
| C10 | Open | Create themed editorial collections. |
| C11 | Open | Document standards for writing, source verification, review, publication, and updates. |

### WS10 Quality Assurance · P0

| Status | Coverage |
| --- | --- |
| Partial | Unit tests for business logic and ranking, backend and PostgreSQL integration, ETL validation, API validation and errors, and end-to-end journeys. Expand existing coverage as the platform changes. |
| Open | React component tests, data quality checks for missing fields and relationships, visual regression for themes and ornaments, accessibility checks for contrast, keyboard and screen readers, and defensive security checks for permissions and misuse. |
| Open | Performance checks for search, page load and imports, complete backup, restore and rollback checks, and usability testing with real users. |
| Open | Build a recommendation benchmark. Label fragrances relevant, partly relevant, or irrelevant for each query. Compare ranking with Precision@K, Recall@K, and nDCG, then collect user feedback. |

| Benchmark query | Expected capability |
| --- | --- |
| Angelic, but not sweet | Respect a negative preference |
| Snowy, slightly milky | Combine sensory characteristics |
| Old cathedral | Interpret a metaphor |
| Seductive with cherry | Combine a vibe and a note |
| Fresh and innocent with apple | Interpret multiple cues |
| Forest after rain | Match an atmosphere |
| Coffee, no vanilla | Honor a preferred note and an excluded note |
| Something unusual | Provide varied recommendations |

### WS11 DevOps & Security · P0

- **Delivered foundation.** Compose, CI and GHCR, Kubernetes manifests, ConfigMaps and Secrets, persistent volumes, rolling updates and rollback procedures, recorded backend recovery, and Terraform S3 configuration.
- **In progress.** [OPS-01 through OPS-06](../project-tracker.md#stabilization-status) cover frontend readiness, the visitor cookie race, the shortlist query, the repository entry point, Compose backup and restore, and CI stability. They are implemented in the stabilization pull request and await CI, merge, and deployment.
- **Open.** Rehearse a Kubernetes restore ([OPS-07](../project-tracker.md#other-open-v1-maintenance)) and automate backups ([OPS-08](../project-tracker.md#other-open-v1-maintenance)). Set up development, staging, and production environments, migration checks, dependency and security scanning, secret management, rate limiting, and deployment automation.
- **Open.** Establish centralized logging, error tracking, metrics, monitoring, automated backups, disaster recovery, and AI usage and cost monitoring. Evaluate object storage and CDN delivery for media.
- **Later.** Evaluate PostgreSQL high availability when reliability needs justify the operating cost. Keep the private beta infrastructure appropriate to a small group.

### WS12 Product Operations · P1/P2

- **Open.** Set up routines for catalog refreshes, educational content updates, and moderation of vibe submissions.
- **Open.** Establish feedback collection, product analytics, and ongoing checks of AI quality and costs for data providers, AI, and hosting.
- **Open.** Assign ongoing ownership of dependency updates, licensing reviews, and incident response.
- **Later.** Evaluate monetization as the public product takes shape.

## How to maintain the backlog

Use the existing hierarchy of workstream → epic → feature → task. For implementation, follow issue → short-lived feature branch → implementation → tests → pull request → review → merge. A task records its objective, dependencies, scope, acceptance criteria, and deliverables.

**Example · BE08-T01 Vibe suggestion submission.** After the vibe domain model, schema, and visitor identity are ready, add the suggestion entity, migration, validation, service, and submission endpoint. Require a name and description, accept optional notes and associations, assign Pending status, and keep pending suggestions out of the public catalog. Verify validation errors with tests. The deliverables are code, migration, unit and integration tests, and API documentation.

| Future documentation area | Material to keep there |
| --- | --- |
| Product | Vision, PRD, user journeys, roadmap, feature backlog |
| Research | Perfumery, sources, competitors, licensing, taxonomy, AI research |
| Architecture | System design, domain and database models, API contracts, decision records |
| Design | Brand, design system, decorative layer, visual profiles, page specifications |
| Data | Data dictionary, source registry, normalization rules, quality reports |
| AI | Recommendation design, evaluation strategy, experiments |
| Testing | Test strategy and scenarios |
| Operations | Deployment, security, and recovery, with links to existing runbooks |
