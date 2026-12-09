# Contextual translations in Content 76

## Audit scope and changes

The audit covered all registered dictionaries at `c6a9c86`. The 34 legacy form attributes and one lemma attribute all occurred in `dictionaries/verbs.xml`. The review covered all 15 existing forms of each of the four verbs, 60 forms in total. Readings, spelling, IDs and lesson references were preserved. Contextual variants were authored for 53 forms and four lemmas.

| Verb | Meaning and government | Changed forms |
| --- | --- | --- |
| `hanashiau` 話し合う | Discuss or talk together. An expressed `companion` uses Japanese と and Polish `z_instrumental`. A person subject role was added. With an explicit singular subject and no expressed companion, Polish “rozmawia” leaves the other participant implicit. | Eight common forms, `te_form`, `potential`, `causative`, `tara`, `volitional`, `imperative`. The passive still describes a topic being discussed. |
| `kariru` 借りる | Borrow from someone. The source uses に and `od_genitive`. | Eight common forms, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |
| `kasu` 貸す | Lend to someone. The recipient uses に and `dative`. | Eight common forms, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |
| `ageru_give` あげる | Give to someone. The recipient uses に and `dative`. | Eight common forms, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |

The eight common forms are `dictionary`, `polite_nonpast`, `plain_negative`, `polite_negative`, `past_plain`, `past_polite`, `past_negative_plain` and `past_negative_polite`. The `tara` forms of `kariru`, `kasu` and `ageru_give` now express the conditional for a specific action (“jeśli pożyczę”, “jeśli dam”). Their `passive` and `causative` forms retain their ordinary values. Voice may change argument function, and the published `target` pattern uses the eight common forms.

Variants store complete Polish text. Add a variant for an existing role in the dictionary or in Studio, using the Kotomi contract in `docs/contextual_translations.md`. Conflicting values in equally specific role combinations require a more specific variant.

## Engine examples

| Before | After | Japanese |
| --- | --- | --- |
| mama rozmawiała ze sobą z starszą siostrą. | mama rozmawiała ze starszą siostrą. | おかあさんはあねとはなしあった。 |
| rodzice rozmawiali ze sobą z starszą siostrą. | rodzice rozmawiali ze starszą siostrą. | りょうしんはあねとはなしあった。 |
| Z kim rozmawia ze sobą mama? | Z kim rozmawia mama? | おかあさんはだれとはなしあうの？ |
| mama pożycza od kogoś od starszej siostry. | mama pożycza od starszej siostry. | おかあさんはあねにかりる。 |
| mama pożycza komuś starszej siostrze. | mama pożycza starszej siostrze. | おかあさんはあねにかす。 |
| mama nie daje komuś starszej siostrze. | mama nie daje starszej siostrze. | おかあさんはあねにあげない。 |

Checks also preserved “rozmawiamy ze sobą” without an expressed companion and “rozmawiam z mamą” with one. Production Content and diagnostic patterns yielded 63 preview and bound-rendering comparisons. A total of 49 Polish outputs changed. The existing `tools/validate_target_c32.py` verified 1,670 realizations in each of the eight forms of `Czasownik z target`, 13,360 total. Repository validation passed.

A separate `pattern_realization_audit.py` run scanned 114 constructions for each verb. It verified 43,888 relationships with zero data errors. The 400-binding and 3,000-node limits per scope left some combinations unverified. The audit does not exhaustively enumerate its generated number ranges.

## Updates

Content 76 uses manifest format 4 and requires Kotomi 1.1.16 or later on Desktop and Mobile. Older updaters reject the format before fetching files. The compatible application still loads earlier Content. Merge Kotomi-Data first, then Kotomi with the current `data` gitlink. Prepare the compatible build for both platforms before making the update available to users.

The meaning and construction of 話し合う were checked against [Kenkyūsha](https://dl.kenkyusha.co.jp/info/mihon_hoka/7674-5024-fukugoudoushi-B5.pdf#page=2). The Polish “z” and “ze” distinction was checked against the [University of Łódź language service](https://www.poradnia-jezykowa.uni.lodz.pl/szczegoly/ze).

## Follow-up audit

The review covered the same 60 forms and all 125 verb lemmas for glosses that include an implicit participant. The ordinary, modal and conditional forms that retain active argument roles yielded the same four confirmed lexemes. The `tara` form of `hanashiau` now uses “jeśli porozmawiamy ze sobą” and full variants with an expressed companion. The `how_many` lemma stores genitive “ile” and “ilu” for explicit `agree:@...`, including values for masculine-personal classes. Published patterns do not add acceptance-only examples.

The seven omitted variants were reviewed by argument function. Passive `hanashiau` describes the topic being discussed and its gloss contains no implied companion. Passive and causative forms of `kariru`, `kasu` and `ageru_give` have a different participant relation or introduce a causer. The published `target` pattern uses other forms. A new passive pattern needs an explicit choice of roles for its lender or recipient.

Equal-specificity variants may share identical values and complement each other's agreement fields. Different values for the same field require a more specific variant. A missing field in an active context produces a lexical diagnostic. `fallback="base"` explicitly permits ordinary realization for the missing field.

Twelve acceptance sentences agreed between preview and bound rendering. The father and plural-friends nouns were diagnostic-only fixtures. Verified outputs include “Ilu przyjaciół rozmawia z nauczycielem?” and “Komu mama dała książkę?”.
