# Create sentence quizzes in Studio

Create a quiz, enter its name and description, then select sentence patterns or
composite patterns. Optionally add named vocabulary filters for the supported dictionary metadata.
Save the project after validation. The quiz appears in the launcher without a new
Python package. Lesson quizzes retain their existing behavior.

Start a profile ID with a lowercase ASCII letter or digit. Later characters
may also include `_` and `-`. IDs must be unique across profiles and enabled
menu packages. For example, the lesson package occupies `lessons`. The disabled
`grammar` menu entry allows a profile with that name. Publish profiles and their
patterns together in Content. Package code continues to use Quiz Update.

Players use the same settings and question presentation for all sentence
profiles. Values within one filter are alternatives; independent filters must all
match. Select at least one value. A profile with adjective types can offer i,
na, or both. A simple adjective composition can also offer 1-3 words per sentence.
Plain/polite transformations retain vocabulary and context while changing forms.

Counting patterns keep their shared optional number range. Pattern restrictions
still apply; fixed values and named numeric sets are preserved. A disjoint range
has no available question. Relative-clause profiles do not acquire extra lexical
controls unless their author explicitly selects filters.

Existing Verbs, Adjectives and Availability keep their stable profile IDs, selected
patterns and settings. Original settings files are preserved and migrate only when
the profile settings file does not yet exist. Executable packages are now only
`grammar` and `lessons`; deleting or renaming a profile never restores an old engine.

Use the current update order at the end of this guide. Quiz Update verifies the
replacement files before atomically retiring the three old first-party packages.
Old Content blocks retirement. Settings, progress and unrelated custom packages
are preserved. Restart after the package update. Downgrading Content below 72 or
reinstalling the retired catalog is unsupported; restore a complete compatible
installation backup instead. Lesson settings and generation do not change.

Renaming a profile changes its label while keeping its ID and settings. A session
ends normally when its available question pool is exhausted.

Modes, directions and forms follow the selected patterns. A mixed selection uses
only the patterns supporting the chosen mode; it does not require deselecting
other patterns. Fixed numeric patterns offer standard generation and their range,
without transformation controls. A form used only in the source prompt does not
make the Japanese answer transformable. Changing patterns or forms refreshes the
available controls. If a saved mode is no longer supported, settings explain the
change and select an available mode, preserving unrelated choices.

Next prepares questions in a worker and uses the existing loading indicator when
needed. Repeated Next requests are ignored while preparation is pending. Leaving
the quiz cancels pending preparation; a late result cannot update the departed
screen. Exhaustion search stays lazy and continues from its previous position.
There is no startup enumeration of all questions.

## Quick filters

Quick Filters are named on/off shortcuts to the existing advanced Word Filter. Choose **+ Add Quick Filter**, enter a name, check one or more vocabulary positions in **Applies to**, choose a property, and deselect unwanted values. A new filter is enabled by default and initially includes every available compatible value. Saving requires a name, a position and at least one value. Editing preserves the existing ID, defaults and selected values. There are no default-enabled or required-group switches in the dialog.

The compact resizable dialog keeps Save/Cancel in a fixed footer. Only values scroll. The scope menu explicitly shows selected positions and offers **All nouns**, **All verbs** or **All adjectives** when useful. **Show affected patterns** lists the complete scope. A single available position is selected automatically. Escape cancels; the active light/dark theme and keyboard navigation remain available.

Studio centrally recognizes alternative **type** selections: two or more filters with the same complete target scope and pairwise disjoint type values form a required group, provided at least one is enabled by default. A single new filter remains optional. Category, ending, feature and usage-role restrictions remain optional even when there are several. Existing explicit required groups are preserved while they have filters. If an edit/removal leaves such a group without an enabled default, its first remaining filter becomes the new-user default; saved learner states are unchanged. Older definitions whose defaults are all off remain optional unless already explicitly required. Runtime reads the stored group policy; it does not infer requirements from quiz IDs, dictionary size or changing vocabulary.

The player shows exactly one checkbox per named filter on Windows, Android and Mobile Preview, even for several positions. The adjective profile's i/na alternatives initially enable both types. Either alternative selects that type; disabling both shows a message naming the required choices. Empty optional groups add no restriction. Empty required groups are rejected before generation, feasibility, exact statistics and exhaustion.

Values and enabled alternatives for the **same target/property use OR**. Different selected positions, properties, advanced Word Filter and mandatory grammar/semantic constraints use **AND**. For **Trzy lubiane rzeczy**, select First noun, Second noun and Third noun with Category = Food. All three positions must then use Food vocabulary. Selecting only First noun restricts only that position. Disabling the single learner checkbox removes this additional restriction.

Targets are stable conceptual identities from analyzed roles. Friendly names distinguish Main verb, Embedded verb, Subject noun, Object noun and numbered nouns. Repeated captions include construction/position context. Equivalent aliases are deduplicated while preserving a saved identity. Purely fixed grammatical elements are not offered for new filters; existing valid selections remain editable. A target absent from a composite alternative adds no condition there. A present target with no compatible vocabulary makes that alternative unavailable. Ambiguous bindings or overlapping different aliases for the same property are rejected with an explanation. No filter binds by its displayed caption.

Properties come from supported Word/Entity metadata and dictionary declarations: Type, Ending, Category, Features and Usage role, where applicable. Only properties with selectable values common to all selected positions are offered. Values are discovered from whole relevant dictionaries, independently of current feasibility; a known value can still produce no compatible questions. Noun entities offer Category, matching their existing runtime contract. Category does not duplicate the compatibility fallback from `Word.categories` to features. Unsupported attributes, forms and identifiers are not offered.

Ending is the dictionary attribute, not the suffix of a conjugated answer. `ending="ru"` can match both godan and ichidan verbs; an advanced `verb.type=godan` further restricts it. Missing optional attributes do not match a selected value. New dictionary values appear automatically and use the existing parser's case normalization. The existing matcher and solver perform all generation and counting; no new DSL or filtering engine is introduced.

### XML definition

```xml
<quick_filters required="adjective.type">
  <quick_filter id="i_adjectives" label="i-adjectives"
                target="adjective" property="type" values="i_adjective"
                default_enabled="true" />
  <quick_filter id="na_adjectives" label="na-adjectives"
                target="adjective" property="type" values="na_adjective"
                default_enabled="true" />
</quick_filters>
```

A multi-position filter uses the optional `targets` list instead of `target`:

```xml
<quick_filters>
  <quick_filter id="food_items" label="Food items"
                targets="first second third" property="category" values="food"
                default_enabled="true" />
</quick_filters>
```

Exactly one of `target` or `targets` is required. Targets are unique stable roles; all share one property and value set. Existing single-target XML is unchanged. `required` is an optional list of `target.property` keys; omitted means optional groups. Each required key must exist and have an enabled default. IDs are unique within the quiz. Names and values are nonempty. `default_enabled` accepts true/false and still defaults to false when omitted in older XML; Studio explicitly writes true for new filters. A quiz cannot mix new and legacy definitions.

### Saved settings and older definitions

Settings store `quick_filter_states` by stable ID. Existing states override defaults; new IDs use defaults; removed IDs produce the existing correction notice. Other settings and advanced expressions are preserved. Multi-target scope changes retain one state and one checkbox. Cached preparation still applies the current profile expression to questions and exact counts. Temporarily unavailable source grammar does not erase declared filters or states.

If a Content update makes an empty selection invalid, the saved choices remain intact. Start opens editable settings with a localized notice; the learner must select an alternative. Loading never overwrites the original file.

The legacy `filters` / `vocabulary_filters` adapter remains. Unrelated Studio edits preserve that XML. Editing a legacy shortcut converts the definition explicitly, with a notice; the central type-alternative policy then applies. Lossless old selections become boolean states. Other restrictions and old allowed-value bounds remain advanced Word Filter conditions. In particular, a legacy restriction for only one position does not silently enable a new multi-position filter: that shortcut stays off and the original single-position condition is retained. An old empty selection blocks starting until reviewed and saved. Repeated load/save does not duplicate restrictions.

### Theme and update order

Install Application **1.1.15+**, then catalog **1.1.17** (Grammar **1.1.16**), before authoring multi-position filters. Content **74** remains unchanged and declares the existing adjective required group. Grammar still accepts Content 72 through its compatibility adapter. Lessons remains **1.1.9**. No translation XML or unrelated dictionary data is changed.

## Custom word types in Studio

Starting with Kotomi 1.1.18, you can give a plain dictionary a pattern
placeholder. Add an entry like this under `<dictionaries>` in `quiz_project.xml`.

```xml
<dictionary id="salutations" file="dictionaries/custom/salutations.xml"
            schema="expression" label="Powitania" placeholder="greeting" />
```

Use the same ID and schema in the dictionary file. Provide ordinary `<word>`
entries with ID, translation and kana. The optional entry field `type` can
serve as a filter. Only `placeholder` names the pattern token. Reopen the
project and enter `{greeting@phrase.translation}` for the question and
`{greeting@phrase.kana}` for the answer in Studio. The alias selects the
same word on both sides. If the dictionary has a word named `hello`,
`{greeting@phrase[id:hello].translation}` restricts the choice to that entry.

Desktop and Web suggest the name, word IDs and fields `id`, `translation`,
`kana`, `kanji`, `romaji`. Mobile runs the same patterns and filters. Add
further types in XML or with the wizard. A name must match `[a-z][a-z0-9_]*` and be unique
within the project. Built-ins, `context`, `pattern`, `question` and the
`target_` prefix are reserved. Each dictionary has one binding. Existing
dictionaries without a declaration retain their original behaviour.

The default profile reuses plain expression semantics. Dictionaries requiring forms
or specialized metadata cannot use it. Inflection and agreement require the
corresponding grammar capability in Core. Validate the entire project before
saving. For inconsistent files, restore the matching dictionary and project
from a single backup.

## Publishing custom word types

Ship Kotomi 1.1.19 on Desktop and Mobile and refresh the Web engine first.
Existing projects require no migration. Back up the project before manual
edits. After adding a declaration, validate
the project, lessons and quizzes, increment the Content revision and rebuild
the manifest. A dictionary with `placeholder` requires format 4 and sets
`min_app_version` to 1.1.18 for plain types. Setting `profile` raises the minimum to 1.1.19.
Older clients reject the update before fetching
payloads. Opening XML manually bypasses this version check. Deliver further
types of this profile through Content Update. Quiz Update still manages
executable packages. Restore a compatible project before rolling back the app.

## Word type wizard and grammar profile

Starting with 1.1.19, choose **Dictionary → New word type** on Desktop or Web.
Enter a display name and a token such as `pointer`. Select the capabilities
you need. The preview shows the filename and pattern syntax. Continue to the
first entry on Desktop or complete it in the same window on Web. Saving that
entry creates the dictionary and declaration together. Cancel leaves the project
unchanged. Export the XML project from Web Studio to move it to Desktop.
Mobile loads the definitions and runs the quizzes. Author types on Desktop or Web.

| Option | Data and behaviour |
| --- | --- |
| `categories` | Supply IDs such as `near far` and assign memberships. The selector `[category:near]` uses this dictionary’s catalog. |
| `features` | Choose features from project grammar. The selector `[feature:identifier]` requires the corresponding feature on an entry. |
| `agreement` | Supply translations for classes and cases. `[agree:@n]` reads the class of a bound word. Use `case` to specify the case and `.translation` for output. |

Combine options as needed. Omit `profile` for a plain dictionary.
Unknown or repeated options are invalid. This example declares a pointing
word in `quiz_project.xml` and uses a noun with the alias `n`.

```xml
<dictionary id="pointer" file="dictionaries/pointer.xml" label="Wskazanie"
            schema="expression" placeholder="pointer" profile="categories agreement" />
```

```text
{pointer@p[category:near,agree:@n].translation} {noun@n.translation}
{pointer@p.kana}{noun@n.kana}
```

For `この` with base translation “ten”, membership `near` and feminine nominative
“ta”, a noun meaning “książka” yields “ta książka” and `このほん`.
Store categories in `<categories>` and the word’s `categories` attribute,
features in `<features>` and agreement in the existing language section
such as `<polish_forms>`. An explicit class value takes priority. A common
value is available only where grammar permits. Active agreement with no
applicable value is an error. Without `agree`, ordinary translation applies.
Profiles do not introduce new conjugation, government or form generation rules.
