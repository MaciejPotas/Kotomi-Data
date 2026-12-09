# Repository instructions

- Write every Git commit message in English, including merge and squash commit messages. This is a standing project rule.

## Content change analysis and completeness

- For non-trivial Content work, follow the requirements workflow in the companion Kotomi repository's `docs/DEVELOPMENT.md`. When available, read the matching checkout's guide; if unavailable, report the limitation and follow the local rules below.
- Establish the intended functional objective and authorized scope. Treat examples and audit findings as investigation starting points, not necessarily the complete scope; do not silently broaden an explicitly bounded correction.
- Investigate all applicable registered dictionaries and dependent grammar, contexts, patterns, lessons and quiz profiles. For a systematic migration, inventory all applicable entries, including those not currently used by a quiz.
- Distinguish missing required data, valid optional data, grammatically inapplicable forms and unsupported engine capabilities. Preserve valid IDs, references, translations, semantic categories and Japanese realizations unless a correction is required by the task. Review generated morphological suggestions before accepting them.
- Verify actual engine consumption of affected Content where applicable, not only XML validity or the presence of individual fields. Use separate production diagnostics, not production-dependent unit tests. Run full project validation before project-save writes as required by the companion Kotomi instructions.
- For systematic migrations, report the actual inventory, reviewed and changed entries, justified exclusions, remaining gaps, and verification coverage. Distinguish lexical-field checks from sentence-generation evidence.
- Assess application compatibility, Content revision, manifests, references and coordinated repository changes where applicable. Keep historical audit records and document follow-up verification separately.
- Scale the depth of investigation to complexity and risk. Clearly distinguish verified behavior, assumptions, unsupported areas and pending checks.

## Data-driven language architecture

- Add lexical variants in Content whenever existing grammatical capabilities can express them. A new word, form, or treatment of an existing role must work without changing the engine, XML parser, validator, or Studio.
- Before adding a field, condition, or rule, trace the existing abstraction from data through runtime and authoring. Prefer one shared mechanism for the entire class of problems. Do not put word IDs or lexical translations in engine or global grammar code.
- For a model change, document the closest existing contract, the generic behavior, how future analogous data will be added, any duplication, and the impact on Core, Desktop, Mobile, authoring, validation, and deployment. Keep the design to the smallest general model needed by demonstrated cases.
- Inventory all affected Content, consumers, and forms. Verify real output and linguistic meaning as well as schema and tests. Cover valid fallbacks, combinations, and unchanged uses.
- For each data-contract change, verify old installations, local migration and failure recovery. Define the application and Content compatibility boundary and the merge and publication order before release.
- Define the preconditions of every fallback. An explicitly active context with incomplete data must surface a diagnostic unless the authored contract permits the ordinary value.
- Share realization decisions between solver, renderer, validation and diagnostics. Verify every execution path that implements the same language contract, including alternative agreement and bound rendering.
- Require combined data only for real conflicts. Treat equivalent values and disjoint agreement entries as compatible. Prove an analogous case can be added solely through data with an independent fixture.

## Test and Content rules

- New tests must use bounded, versioned fixtures. Never load, copy or regenerate fixtures from production vocabulary during tests.
- Any new exception reading shipped Content requires an explicit PR rationale: the production invariant being checked, why a fixture cannot check it, the exact files needed, and the expected cost as Content grows. Merely naming a lesson or calling a check a data audit is not a justification.
- Register approved exceptions by exact test ID. A marker alone never grants production access. Keep release-metadata checks separate from lexical-content access.

- Do not freeze a real lesson or quiz inventory in tests, including word counts and group-specific rules. Use bounded mutation fixtures for validator behavior and keep general published-reference/lexical-quality checks.
- The companion Kotomi `tests/conftest.py` registers each Content exception with `invariant`, `fixture_gap`, `file_scope`, and `growth_cost`, and enforces file scope during the combined suite.
- Keep `docs/pl` and `docs/eng` guides equivalent. Retirement belongs only in `quiz_project.xml`; never delete user files merely because a dictionary is retired.
