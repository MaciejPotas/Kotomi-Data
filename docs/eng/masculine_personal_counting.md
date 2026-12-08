# Masculine-personal counting in Content 76

Baseline is Content 75 (`c6a9c86`) and Kotomi `3d3fa31`. This is the follow-up to
construction finding `CONSTRUCTION-98296b52207b`. The earlier agreement audit
records the forms available at its own baseline. [Agreement audit](polish_agreement_audit.md)

| Registered dictionaries | Inventory and decision |
| --- | --- |
| Nouns (119) | The singular masculine-personal entries `friend`, `teacher`, `roujin`, `programmer`, `ani`, `oniisan`, `otouto`, `oya`, `shinyuu`, `nikushin`, `aruji`, `shujin_husband`, `shujin_owner`, `sofu`, `sosen`, `senzo` already have the seven singular cases and both complete counted profiles. The full phrases retain agreement within each stored form. |
| Plural masculine-personal nouns (included above) | `fukei` (*opiekunowie*) can count individual guardians. It gains `person` with both counted profiles and does not allow quantity one. `ryoushin` (*rodzice*, both parents) and `sofubo` (*dziadkowie*, the grandparents including grandmothers) keep their collective senses. The singular countable lexemes `oya` and `sofu` support the individual readings. The pair or mixed-family readings would require a collective numeral or a group-count construction. |
| Numbers (11) | `one` was complete. `two`, `three`, `four`, `five`, `six`, `seven`, `eight`, `nine`, `ten` and `twenty` gain the masculine-personal vocative. The existing nominative and accusative forms distinguish personal counts, and the shared oblique forms remain valid. There are no lexical entries for 12 or 22. |
| Interrogatives (22) | `how_many` gains its case and personal forms while retaining `quantity_symbol="how_many"`. The 21 other entries have independent intents. Attributive interrogatives already store their agreement. `nannin`, `ikutsu` and `nansai` supply whole question phrases with their own intents. |
| Adjectives (94) and demonstratives (6) | All 94 adjectives and the attributive `kono`, `sono`, `ano` already have all seven masculine-personal plural cells. `kore`, `sore`, `are` are standalone forms. |
| Verbs (125), copula (1), counters (23) | The application existential catalog supplies singular, masculine-personal plural and impersonal predicates for `iru`. `kuru` and the other eligible verbs in the relative count question use their stored neuter subject forms. The Japanese copula and counters keep their existing target roles. |
| Connectors (7), adverbs (16), expressions (2) | These entries do not inflect with a counted noun. |

The five audited existential patterns and `Przydawki / Liczba osób` use the shared
engine. Fixed clock, age, frequency and floor counters take numeric IDs or a
standalone `how_many`. `fukei` and `sofubo` keep their lesson references. Existing
quiz profiles and context definitions already express the needed bindings.

Repeat the production acceptance check from the companion application root with
`python data/tools/validate_masculine_counting.py --kotomi .`. The check validates
the loaded project, audits stored fields, exercises the changed data with shipped
patterns and verifies preview, shared generation, bound replay and quiz preflight.
The bounded application tests cover 12 and 22, missing field ownership and exact
enumeration for two groups. For the 2–4 and compound constructions, see the
[Polish Language Council](https://rjp.pan.pl/skladnia-liczebnikow/) and the
[SGJP treatment of collective numerals](https://sgjp.pl/static/pdf/Podstawy_teoretyczne_SGJP.pdf?1656689783=#page=70).

Publish Content 76 with Kotomi Application 1.1.16. Review and merge Data first,
then verify the application gitlink and both application manifests against the
reviewed pair. The existing Quiz catalog and Content manifest format apply.
