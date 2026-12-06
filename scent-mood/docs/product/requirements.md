# Scent Mood product requirements

This PRD translates the [product vision](vision.md) and the supplied Master Development Plan into requirements that can be verified. The [roadmap](roadmap.md) sets delivery order. The [backlog](backlog.md) tracks implementation. The [current state](current-state.md) records what already works, and the [decision log](decisions.md) records the choices still needed.

## Users and journeys

| Journey | User and objective | Expected outcome |
| --- | --- | --- |
| Discover by vibe | A beginner starts with a feeling or explores a curated vibe. | They find a manageable set of real fragrances and understand why each one fits. |
| Refine discovery | An enthusiast uses free text, exact notes, or exclusions. | Results respect explicit refinements and show how the app interpreted the request. |
| Understand a fragrance | A learner or experienced collector investigates a fragrance, ingredient, impression, or variant. | The profile distinguishes composition, subjective perception, and vibe, with relevant sources and library links. |
| Save and revisit | A visitor saves fragrances from discovery or catalog results. A later account holder organizes their collection. | Saves persist in the current browser. The planned wardrobe adds owned fragrances, wishlists, collections, and preferences. |
| Suggest a vibe | A visitor proposes a missing vibe and an editor reviews it. | The submission enters moderation and becomes public only through the publishing workflow. |

## Functional requirements

Phase labels refer to the intended delivery point. Baseline requirements protect existing user behavior during V2 work.

| ID | Scope | Requirement | Acceptance evidence |
| --- | --- | --- | --- |
| FR-01 | Baseline · Finder | Support one or two of the six current moods and optional preferred note, family, and time. Return up to three deterministic results with matching explanations. | The Mysterious, Cherry, and Evening example returns Lost Cherry, A City on Fire, and Slow Explosions in that order. |
| FR-02 | Baseline · Catalog | Search names and brands case-insensitively and combine exact note, family, season, and time filters. | All selected notes must match. A year-round fragrance can match any selected season. Empty results and filter reset are handled. |
| FR-03 | Baseline · Shortlist | Allow anonymous visitors to save, view, and remove active fragrances. Persist saves in PostgreSQL across reloads and backend replacement. Isolate visitors' lists. | A saved item survives a reload. A separate browser context starts with its own list. A simultaneous first visit in two tabs must not strand a save after the cookie is established. |
| FR-04 | 01 · Catalog and ingestion | Maintain stable fragrance identities, distinguish concentrations and editions, track source and rights information, and support repeatable catalog imports. Extend catalog browsing with pagination and sorting as the dataset grows. | A repeat import produces no duplicates, preserves existing saves, and retains source information. The catalog can distinguish two variants in representative fixtures. |
| FR-05 | 01–02 · Interface and atmosphere | Provide shared responsive components, light and dark themes, ornamental and minimal modes, and fragrance-specific atmosphere with visual fallbacks. | Finder, results, and fragrance details remain usable in each supported presentation. Profiles without atmosphere assets still render their content. |
| FR-06 | 02 · Vibe discovery | Publish an initial set of at least 40 curated vibes with definitions, categories, aliases, associations, boundaries, and visual profiles. Map fragrances to one or more vibes with an explanation. | The Vibe Explorer exposes the curated profiles and users can open a vibe and find related fragrances. |
| FR-07 | 02 · Free-text discovery | Interpret vibe, sensory traits, preferences, and exclusions from everyday language. Combine structured filters with semantic discovery and explain the results. | The snowy, cold, slightly sweet, milky example preserves each signal and the preference against a strong gourmand impression. Exact exclusions are tested explicitly. |
| FR-08 | 02–03 · Fragrance details | Show the fragrance identity and source information, composition, curated vibes, and available perception evidence. Add perception profiles as the evidence becomes available. | A user can tell a listed note from a reported impression and a curated vibe. Differing impressions retain their evidence and uncertainty. |
| FR-09 | 03 · Olfactory Library | Publish sourced fundamentals, families, notes, accords, note combinations, and insights. Link educational entries and fragrance profiles where relevant. | A user can navigate between a fragrance and a related entry. Educational material is reviewed and traceable to its sources. |
| FR-10 | 03 · Perception and editorial review | Use permitted evidence to extract and summarize perceptions. Give editors a workflow for reviewing factual and AI-assisted content before publication. | Reviewers can inspect supporting and conflicting evidence. Draft content remains unpublished until reviewed. |
| FR-11 | 04 · Wardrobe and preferences | Add accounts, owned and wishlist collections, preferences, and a way to carry existing visitor saves into an account. | A beta user can revisit collections and retain their prior saves through the account transition. |
| FR-12 | 04 · Vibe suggestions | Accept a proposed name and description with optional notes and associations. Track moderation decisions and publishing. | New suggestions start Pending. Editors can approve, edit, merge, or reject them and record a reason. The public catalog shows only published profiles. |
| FR-13 | 05 · Advanced discovery | Evaluate comparison, similarity and dupes, personalized ranking, Scent Identity, and discovery from images or music. | Each feature enters committed release scope after its data, rights, and evaluation dependencies are satisfied. |

## Non-functional requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| NFR-01 | **Accessible and responsive.** Support mobile and desktop layouts, keyboard access, readable contrast, and understandable loading, empty, and error states. Decorative modes preserve the content and controls needed to complete a task. | Exercise key journeys on a narrow viewport and by keyboard. Include contrast and screen-reader checks as UI scope expands. |
| NFR-02 | **Data integrity and provenance.** Keep PostgreSQL as the runtime source of truth. Keep IDs stable, validate imports, preserve saves, and record provenance and permitted reuse for imported data, reviews, and media. | Repeat an import and verify row identity, validity, and save integrity. Record source permissions before bulk import or review ingestion. |
| NFR-03 | **Explainability and evidence quality.** Explain which signals influenced discovery and distinguish factual composition, reported perception, and editorial vibe. Review generated factual material before publication. | Compare the output against structured signals or cited evidence. Include examples with conflicting perceptions and incomplete data. |
| NFR-04 | **Quality, performance, and operating cost.** Use the rule-based engine as the recommendation baseline. Measure search quality, response time, and cost before selecting AI or semantic retrieval infrastructure. Monitor UI load and import performance as data grows. | Use manually judged queries and report result quality, speed, and cost. Numeric targets remain open in the decision log. |
| NFR-05 | **Privacy and authorization.** Preserve visitor isolation and restrict publishing, moderation, and administration to authorized roles as those features ship. Account functionality includes account and data deletion. | Verify role boundaries, isolated visitor saves, and the account lifecycle when implemented. |
| NFR-06 | **Availability and recovery.** Keep the static frontend reachable during an API or database outage and handle failures in affected views. Preserve data through application rollouts and verify backup and restoration with populated shortlists. | Simulate API or database unavailability. Prove a saved item survives a restore and is visible through its original visitor identity. |
| NFR-07 | **Maintainability and regression coverage.** Evolve the existing stack through versioned migrations, agreed API contracts, modular backend boundaries, and CI coverage for existing discovery, catalog, and shortlist journeys. | Pass unit and browser checks on the affected flows before release. Verify schema compatibility and migration behavior for changes that affect stored data. |

Public release and potential monetization depend on proven product quality, rights, security, and operational readiness. The source provider, final schema and taxonomy, authentication mechanism, model and retrieval stack, and numeric quality targets remain in the [open questions](decisions.md#open-questions).
