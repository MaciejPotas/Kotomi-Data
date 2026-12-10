# Linguistic integrity and grammatical ownership

This guide applies to dictionary, lesson-local vocabulary, context, pattern and related Content changes. The mandatory rules are in [AGENTS.md](../../AGENTS.md).

## Separate lexical meaning from construction

| Layer | Responsibility |
| --- | --- |
| Lexical entry | Actual lexical meaning, reading, spelling, classification and applicable lexical metadata. |
| Authored forms and contextual variants | Correct values under the existing form or contextual translation contract; no invented fallback. |
| Patterns and grammatical mechanisms | Composition, Japanese particles, source-language case, agreement, government and semantic relations, according to existing ownership. |

Canonical values are defined by the particular dictionary schema; do not replace existing supported forms with bare stems. A fixed expression can legitimately contain grammatical material. For example, しかたがない (仕方がない) is an established expression and Polish `bać się` includes the reflexive element. A suffix blacklist cannot establish lexical correctness.

## Examples and anti-patterns

- If the intended lexical item is ちかく (近く), meaning "nearby" or "vicinity" in an appropriate context, do not store ちかくに as its canonical value merely because the current pattern requires に. Compare 近くに住んでいます, 近くで買いました and 駅の近く. These are illustrative language examples, not claims that one existing Kotomi dictionary schema supports all three functions or that a specific entry must be added.
- Do not store ほんを instead of ほん merely to express an object, or "do szkoły" instead of the canonical meaning "szkoła" merely to express a destination. Use the existing construction and realization contracts.
- Do not assign inaccurate semantic categories, remove legitimate restrictions, or create one duplicate entry per particle or pattern to obtain a desired result. Distinct senses and genuinely different grammatical functions can justify separate entries where the model supports them.
- Do not invent missing inflection, translation, reading or semantic metadata. Check authoritative linguistic references when uncertain and inspect the existing schema, analogous entries and actual consumers before making a decision.

## Review checklist

For every changed lexical entry or linguistic contract, apply the relevant checks. Scale verification to risk and authorized scope.

1. Identify the intended meaning and canonical owner. Check the existing data and grammar before changing either.
2. Review canonical meanings, kana, kanji, romaji where present, classification, categories, applicable forms and restrictions independently of generated output.
3. Check that grammatical material belongs in the relevant field or construction, that legitimate fixed expressions are preserved, and that no data workaround or unjustified duplicate was introduced.
4. Verify the intended output and relevant alternative contexts, including ordinary vocabulary usage when applicable. Distinguish a data inspection from actual generation evidence. Check for duplicated particles, wrong cases, unnatural wording and unintended eligibility changes.
5. For systematic changes, inventory affected entries and consumers. For a scoped correction, report broader findings separately rather than silently expanding the task.
6. If the architecture cannot express a valid result, report the missing capability, owner and proposed generic solution. Do not mark an unresolved mandatory criterion complete.

Use bounded independent fixtures for unit tests and the existing separate Content diagnostics for production data. Report exact checks, results, uncertainties, and pending verification. A successful XML check or generated example is not enough on its own.

See [dictionary and context vocabulary contracts](context_vocabulary.md) and [contextual translations](contextual_translations.md).
