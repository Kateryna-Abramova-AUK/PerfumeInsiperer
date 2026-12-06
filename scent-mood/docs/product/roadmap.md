# Scent Mood roadmap

Phase 00, Research & Product Foundation, is the current phase. The [current state](current-state.md) is the starting point. The [PRD](requirements.md) defines target behavior and the [backlog](backlog.md) details the work.

## Roadmap and phase exits

| Phase | Status | Planning estimate | Scope and exit |
| --- | --- | --- | --- |
| **00 Research & Product Foundation** | Current | 2–4 weeks | Agree on product requirements and the initial domain model, verify sources for the first import, and address the highest-priority V1 debt. |
| **01 Core Platform V2** | Planned | 3–5 weeks | Deliver the shared design system and themes, canonical schema, ETL, and API foundation. Existing journeys still pass against the new foundation. |
| **02 Fragrance Discovery V2** | Planned | 3–5 weeks | Deliver 40+ vibes, Finder, Fragrance Details, atmosphere cards, and explainable semantic discovery. Users can find real fragrances from both vibe selections and free text. |
| **03 Knowledge & Perception** | Planned | 4–6 weeks | Publish the Olfactory Library, note insights, and evidence-backed perception profiles. Add review ingestion where permitted, AI enrichment, and moderation for editorial and AI-assisted content. |
| **04 Personal Experience & Private Beta** | Planned | 3–5 weeks | Add accounts, wardrobe, preferences, and vibe suggestions. Run usability tests and feedback sessions with a small group. |
| **05 Advanced Discovery & Public Product** | Later | Long-term | Evaluate comparison, dupes, personalization, Scent Identity, and image or music discovery. Broader release and possible monetization depend on rights, security, stability, and operating costs. |

These are the original planning estimates for a solo project. Calendar commitments depend on available time and the results of research. The product milestones are V1 University Project, V2 Discovery Platform, V3 Fragrance Intelligence, V4 Personal Scent Experience, and V5 Public Product.

## Dependencies and next work

- **Critical path.** Perfumery and source research → domain model → database and API design → ETL and canonical catalog → vibe and discovery features.
- **Parallel work.** Start the PRD, source and rights research, and design-system audit in parallel. Prototype Finder and Fragrance Details with a small fixture dataset while the data model takes shape. The existing P0 maintenance tasks can also proceed independently.
- **Release gates.** Verify rights and the data model before bulk import, align API contracts before integration, define the taxonomy before a full Vibe Engine, and confirm permitted review sources before perception analysis. Establish visual profiles and an asset library before automating fragrance visuals. Personalization depends on profiles and feedback, and credible dupes depend on enough reliable fragrance data. Evaluate semantic search against the current rules before adopting a model or vector store.
- **Next deliverables.** Build the API and dataset comparison with representative responses and draft the first glossary and taxonomy rules. Validate open PRD questions as research progresses.

| Planned working session | Deliverable |
| --- | --- |
| 1. Product foundation | PRD and recorded concept |
| 2. API and dataset research | Source comparison and sample responses |
| 3. Legal and image research | Content usage rules |
| 4. Perfumery research | Domain vocabulary and model inputs |
| 5. Vibe taxonomy | Initial 40+ structured vibe profiles |
| 6. Competitor and UX research | Comparative findings |
| 7. System architecture | Target architecture |
| 8. Database design | ER diagram and data dictionary |
| 9. Visual design system | Themes, components, and decorative layer |
| 10. Implementation planning | Detailed development backlog |

Sessions 2–6 can overlap. Research on AI, perception, and similarity continues as those features approach.
