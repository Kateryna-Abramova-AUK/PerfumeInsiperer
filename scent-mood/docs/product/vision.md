# Scent Mood product vision

*Discover. Understand. Experience.*

Scent Mood is a fragrance discovery and learning platform. It helps someone start with a feeling, an image they have in mind, or something they already know about perfume, then find real fragrances and understand why each one might fit. The university project’s working Finder, catalog, and shortlist are the foundation for a product that brings together perfumery research, software and data engineering, AI, UX, and DevOps.

This document records the product direction from the Scent Mood Master Development Plan. See the [PRD](requirements.md) for requirements and the [project tracker](../project-tracker.md) for the Product Foundation index and sprint status.

## Who it serves

| Audience | What Scent Mood helps them do |
| --- | --- |
| Beginners | Start with everyday language, discover a few plausible fragrances, and learn the vocabulary as they explore. |
| Fragrance enthusiasts | Refine searches by vibes, notes, accords, and sensory traits. Compare why fragrances with similar compositions can feel different. |
| Experienced users | Examine fragrance variants, source information, and evidence behind conflicting perceptions. Explore similarity across composition, perception, and vibe. |

## The three levels of a fragrance profile

| Level | Question it answers | What it contains |
| --- | --- | --- |
| **Composition** | What is listed for this fragrance? | Brand, line, concentration, edition, family, notes, accords, and their sources. |
| **Perception** | How do people experience it? | Reported impressions such as milky or coconut-like, differences between observers, and the evidence and confidence behind a summary. |
| **Vibe** | What atmosphere does it evoke? | Editorial or evidence-informed associations such as Angelic or Snowy, with explanations and a visual profile. |

A fragrance can carry a coconut-like impression without a listed coconut note. A **note** such as Vanilla, an **accord** such as Lactonic, a **sensory trait** such as Cold, an **occasion** such as Wedding, a **perceived impression** such as Coconut-like, and a **vibe** such as Angelic each have a distinct meaning in the domain model. The Finder can combine them naturally in one search.

## Discovery, learning, and personal use

- **Discover.** Explore a curated Vibe Explorer, browse the catalog, or describe a fragrance in everyday language. The planned Finder combines vibes, positive and negative preferences, sensory traits, and exact refinements. Results explain which signals matched. For example, “Something snowy, cold, slightly sweet, maybe milky, but not too gourmand” combines the Snowy vibe with coolness, low-to-moderate sweetness, an optional milky impression, and a preference against a strong gourmand character.
- **Understand.** Open a fragrance detail page to see composition, perception, and vibes together, with evidence and related fragrances. Use the Olfactory Library to explore families, notes, accords, combinations, and polarizing impressions. Cross-links let a user move between learning and discovery.
- **Experience.** Give fragrance profiles an atmosphere through palettes, botanical motifs, textures, and moodboards. Keep comparison, saving, and reading easy on mobile and with keyboard navigation.
- **Keep exploring.** Build on the anonymous shortlist with an account-based Scent Wardrobe for owned fragrances, wishlists, collections, and preferences. User-submitted vibes enter a moderation queue for review before publication. Comparison, dupes, Scent Identity, and image or music discovery belong to later phases.

## Vibe taxonomy

The first expanded taxonomy targets **40+ curated vibes**. Each profile should define a label, category, plain-language description, aliases, associations, boundaries with similar vibes, links to olfactory traits, and a visual profile. Fragrances can map to several vibes, with an explanation for each match. The six moods in the current finder give the team a baseline for testing the broader taxonomy.

Vibe suggestions can include notes and associations. Moderators can refine, approve, merge, or reject a suggestion and record the reason. The public taxonomy consists of published profiles.

## Content and evidence

A vibe profile serves discovery, recommendation explanations, visual direction, and the Olfactory Library. The library connects perfumery fundamentals, fragrance families, accords, notes, and combinations to relatable examples. Fragrance narratives and editorial collections give users another way to explore. Research, source verification, editorial review, and updates apply to educational content as well as recommendation evidence. AI-assisted drafts go through the same editorial review.

## Visual identity

Extend the illustrated landing page’s botanical and ornamental character across the product. Establish three layers in the design system so pages can share controls and visual rules while individual fragrances have their own atmosphere.

1. **Base interface.** Shared typography, color, spacing, layouts, and accessible components in light and dark themes.
2. **Decorative layer.** Ornaments, lace, frames, and texture with an ornamental or minimal presentation preference.
3. **Fragrance atmosphere.** Vibe- and fragrance-specific colors, botanical motifs, illustrations, and moodboards with fallback visuals.

Build Finder and Fragrance Details wireframes from the shared system. Imagery supports orientation and atmosphere, while text, controls, and explanations carry the information needed to use the product.

## Data and architecture direction

- Extend the working React and Vite frontend, Java and Spring Boot backend, PostgreSQL and Flyway database, and Python ETL. Use a modular monolith as the design direction so catalog, olfactory knowledge, vibes, discovery, perception, media, users, and administration can develop within one backend deployment. The domain model and schema still need research and design.
- Keep PostgreSQL as the runtime source of truth. Evolve the ETL toward source traceability, canonical fragrance and variant identities, field-level provenance, license metadata, and repeatable imports. Store or publish snapshots and media in S3-compatible storage where appropriate.
- Verify source coverage and usage rights before a large import. Assess data, reviews, and images separately for storage, attribution, display, and permitted reuse. Maintain attribution and evidence through both publishing and updates.
- Carry forward the existing Nginx, Docker, GitHub Actions, Kubernetes, and Terraform setup as the delivery foundation.

### Proposed domain model

These are logical domains and candidate entities for research and design.

| Domain | Candidate entities |
| --- | --- |
| Catalog | Brand, FragranceLine, Fragrance, Concentration, Edition |
| Olfactory knowledge | Note, Accord, FragranceFamily, NoteCombination, NoteInsight |
| Vibes | Vibe, VibeCategory, VibeAlias, FragranceVibe, VibeSuggestion |
| Perception | Review, PerceptionProfile, PerceptionSignal, Evidence |
| Media | VisualAsset, VisualProfile, Moodboard, License |
| Data provenance | DataSource, SourceRecord, FieldEvidence, ImportJob |
| Users | User, Visitor, Wardrobe, Collection, Preference |
| Administration | Role, ModerationDecision, AuditLog, ReviewQueue |

## AI direction

Start with the explainable rule-based engine already in the product. Build a set of realistic queries and manually judged fragrance matches to compare later approaches against that baseline. Evaluate natural-language interpretation and semantic search first, then combine semantic matches with structured filters and ranking where the results improve. Consider pgvector once retrieval tests justify it.

Use permitted evidence for perception extraction, surface conflicting impressions and uncertainty, and review generated factual or editorial content before publishing it. AI can also propose fragrance-to-vibe assignments and help reviewers identify duplicates or evaluate suggestions. Personalization depends on profiles and feedback. Image and music interpretation are later discovery experiments. Compare local and cloud options on measured quality, speed, and cost before choosing a model.

## Product principles

- Research perfume terminology and data sources before committing to schema and taxonomy choices.
- Prefer a smaller, reliable catalog with clear provenance and rights.
- Make recommendations explainable and keep the interface approachable at every knowledge level.
- Invest in AI where evaluation shows that it improves discovery or the quality of the fragrance profiles.
- Treat visual accessibility, content accuracy, and continuous testing as product quality.
- Keep module boundaries clear so product areas can evolve independently.
- Preserve the working discovery, catalog, and shortlist flows as the platform evolves.
