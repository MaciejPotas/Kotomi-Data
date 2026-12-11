# Content-owned noun categories

`quiz_project.xml` declares `<semantic_categories file="grammar/categories.xml" />`.
The complete catalog uses `<noun_categories schema_version="2">` and entries such
as `<category id="body_part" parent="concrete" label="Body part" />`.

Add a unique lowercase ID, one optional existing parent, an optional label and an
optional `selectable="true|false"` flag. All parents must be declared in the same
catalog. Multiple parents are unsupported. Nouns select leaf or other selectable
categories; verbs, adjectives and noun selectors can accept broader parents.
Retain categories referenced by application role defaults and existing Content.

The new Kotomi loader must be installed once. Subsequent category additions use
Content updates only, provided they need no new grammar algorithm. Older Content
without this manifest element uses Kotomi's compatibility catalog. Existing
category IDs explicitly declared here are not rewritten by legacy migrations.

After editing, run `python tools/validate_repository.py`,
`python -m unittest discover -s tests -v`, and the companion Kotomi structural
validation. The standalone validator checks duplicate/unknown categories,
selectability, missing parents and cycles. `tests/test_noun_category_catalog.py`
uses tiny independent fixtures. Kotomi additionally checks pattern constraints and
exposes the catalog in Studio. Runtime/cache dependency checks include this file.

The Data validator also checks explicit `category:id` properties in canonical
`noun[...]` and `adverb[...]` tokens in both question and answer, including
composite templates. Noun IDs use this catalog; adverb IDs use the separate
`adverbs` dictionary catalog. Errors identify the pattern, field and unknown ID.
This is a reference check, not another DSL parser: malformed syntax, unsupported
selectors, alias rules and composite expansion remain Kotomi's responsibility.
Content without `semantic_categories` retains its previous behavior. Synthetic
coverage is in `tests/test_pattern_category_references.py`.

Increment `content_revision.json` and regenerate `content_update_manifest.json`
with Kotomi's `write_content_manifest` tooling. All category changes must be in
the same Content snapshot as the words and patterns using them. No translation,
form, counting algorithm or DSL semantics are changed by a category declaration.

## Buildings and rooms

In the shipped Content, `building` retains its broad meaning for places that
can be entered, location-relative patterns and existing filters. Classify
a freestanding structure as `building_structure` and an indoor room as
`room`. Both inherit `building`. The `attendance_facility` category inherits
`building_structure`. A school or a gym keeps its attendance role. A kitchen,
bedroom, office room or generic room stays available for `hairu` and ordinary
location and destination relations. `baiten` remains `place` because a shop
counter within another facility need not be a building.

Use the most specific meaning-based category when it covers a role. `tateru`
accepts `building_structure`, including a newly added structure or attendance
facility without a word-ID list. Use exact IDs only for a genuine lexical
restriction that the available categories cannot express. Counting classes
and Polish relation profiles remain independent of noun categories.

The two categories use the existing Content-owned catalog. Older catalogs and
unmodified user nouns classified as `building` stay readable and keep broad
membership. To offer such a noun to a construction requiring a specific leaf,
classify it in Studio according to its meaning. No automatic reclassification
of local vocabulary is performed. Update the category catalog and its noun
and verb references together through the Content manifest.
