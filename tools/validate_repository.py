from __future__ import annotations

import hashlib
import re
import json
from pathlib import Path
from itertools import combinations
from urllib.parse import parse_qs, urlsplit
import xml.etree.ElementTree as ET



ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".py", ".xml", ".json", ".md", ".txt"}

LESSON_SCHEMA_FILE = "lessons/lessons.xml"
PROJECT_RESOURCES = {
    "semantic_categories": "grammar/categories.xml",
    "contexts": "grammar/contexts.xml",
    "counting": "grammar/counting.xml",
    "sentence_maps": "patterns/sentence_maps.xml",
    "sentence_quizzes": "patterns/sentence_quizzes.xml",
}

# Reserved by the public pattern syntax. Independent Data validation must
# prevent extensions from replacing these bindings or their category catalogs.
BUILTIN_BINDINGS = {
    "adjective": "adjectives", "adverb": "adverbs", "connector": "connectors",
    "copula": "copulas", "counter": "counters", "demonstrative": "demonstratives",
    "expression": "expressions", "interrogative": "interrogatives", "noun": "nouns",
    "number": "numbers", "verb": "verbs",
}


def validate_placeholder(kind: str, dictionary: str, seen) -> None:
    if (not re.fullmatch(r"[a-z][a-z0-9_]*", kind) or kind in seen
            or kind.startswith("target_") or kind in {"context", "pattern", "question", "relative"}
            or kind in BUILTIN_BINDINGS or dictionary in BUILTIN_BINDINGS.values()):
        raise AssertionError(f"Invalid, reserved or duplicate placeholder: {kind} for {dictionary}")


def project_schema_files(root: Path) -> set[str]:
    """The project owns dictionary membership. Never fingerprint a developer's checkout on import."""
    project = ET.parse(root / "quiz_project.xml").getroot()
    files = {"quiz_project.xml", *PROJECT_RESOURCES.values()}
    for tag, expected in PROJECT_RESOURCES.items():
        if [node.get("file") for node in project.findall(tag)] != [expected]:
            raise AssertionError(f"Expected a single {tag} resource at {expected}")
    ids, paths, placeholders = set(), set(), set()
    for entry in project.findall("./dictionaries/dictionary"):
        name = entry.get("id", "")
        path = entry.get("file", "")
        parts = path.split("/")
        if not re.fullmatch(r"[a-z0-9_]+", name) or name in ids:
            raise AssertionError(f"Invalid or duplicate dictionary id: {name}")
        if (parts[0] != "dictionaries" or not path.endswith(".xml")
                or any(not part or part.endswith((" ", ".")) or "\\" in part or ":" in part for part in parts)
                or path.casefold() in paths
                or not (root / path).resolve().is_relative_to((root / "dictionaries").resolve())):
            raise AssertionError(f"Invalid or duplicate dictionary file: {path}")
        if "profile" in entry.attrib:
            flags = entry.get("profile").split()
            if ("placeholder" not in entry.attrib or not flags or len(set(flags)) != len(flags)
                    or set(flags) - {"categories", "features", "agreement"}):
                raise AssertionError(f"Invalid word profile for {name}")
        if "placeholder" in entry.attrib:
            kind = entry.get("placeholder")
            validate_placeholder(kind, name, placeholders)
            source = ET.parse(root / path).getroot()
            schema = entry.get("schema") or name.rstrip("s") or "generic"
            if source.get("id") != name or source.get("schema", schema) != schema:
                raise AssertionError(f"Dictionary mismatch for placeholder: {kind}")
            placeholders.add(kind)
        ids.add(name)
        paths.add(path.casefold())
        files.add(path)
    if not ids:
        raise AssertionError("Project needs at least one dictionary")
    references = [node.get("file") for node in project.iter() if "file" in node.attrib]
    if sorted(references) != sorted(files - {"quiz_project.xml"}):
        raise AssertionError("Unexpected project file references")
    return files


CONTENT_DIRECTORIES = {
    "dictionaries",
    "grammar",
    "lessons",
    "patterns",
    "quizzes",
    "tools",
}
ROOT_XML_FILES = {"quiz_project.xml"}
WORD_FORM_ATTRIBUTES = {
    "ref",
    "translation",
    "kana",
    "kanji",
    "romaji",
}

def unexpected_word_form_attributes(attributes: object) -> set[str]:
    """Return attributes that do not belong in a word-local form value."""

    return set(attributes) - WORD_FORM_ATTRIBUTES


def validate_contextual_translations(schema: str, parent: ET.Element) -> None:
    """Check the published XML shape. Kotomi validates grammar references."""
    sections = parent.findall("contextual_translations")
    if not sections:
        return
    if (schema != "verb" or len(sections) != 1 or sections[0].attrib
            or not len(sections[0]) or (sections[0].text or "").strip()):
        raise AssertionError("Invalid contextual_translations section")
    role_values = {}
    for item in sections[0]:
        names = item.get("roles", "").split()
        roles = frozenset(names)
        value = item.get("value", "").strip()
        fallback = item.get("fallback")
        if (item.tag != "translation" or set(item.attrib) - {"roles", "value", "fallback"}
                or len(roles) != len(names) or not roles or roles in role_values
                or (item.text or "").strip() or (item.tail or "").strip()
                or fallback not in (None, "base")
                or ("value" in item.attrib and not value) or (not value and not len(item) and fallback is None)):
            raise AssertionError("Invalid contextual translation")
        values = {"": value} if value else {}
        role_values[roles] = values
        if len(item):
            agreement = item[0]
            if (parent.tag != "form" or len(item) != 1 or agreement.tag != "agreement_translations"
                    or agreement.attrib or not len(agreement) or (agreement.text or "").strip()):
                raise AssertionError("Invalid contextual agreement_translations section")
            for entry in agreement:
                key = entry.get("class", "").strip()
                gloss = entry.get("value", "").strip()
                if (entry.tag != "translation" or set(entry.attrib) != {"class", "value"}
                        or not key or key in values or not gloss or len(entry)
                        or (entry.text or "").strip() or (entry.tail or "").strip()):
                    raise AssertionError("Invalid contextual agreement translation")
                values[key] = gloss
    # Standalone Data CI checks the XML contract without the private app checkout.
    # The integrated Kotomi validator also checks the actual roles and language catalog.
    for left, right in combinations(role_values, 2):
        if len(left) != len(right):
            continue
        a, b = role_values[left], role_values[right]
        if any(a[field] != b[field] for field in a.keys() & b.keys()):
            if not any(len(roles) > len(left) and roles <= (left | right) for roles in role_values):
                raise AssertionError("Conflicting contextual translations require a more specific variant")


def load_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"{path.name} must contain a JSON object")
    return value


def normalized_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if path.suffix.casefold() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return data


def file_hash(path: Path) -> str:
    return hashlib.sha256(normalized_bytes(path)).hexdigest()


def validate_repository_layout() -> None:
    root_xml = {path.name for path in ROOT.glob("*.xml")}
    if root_xml != ROOT_XML_FILES:
        raise AssertionError(
            "Only quiz_project.xml may remain at repository root, "
            f"found={sorted(root_xml)}"
        )

    for directory_name in sorted(CONTENT_DIRECTORIES):
        directory = ROOT / directory_name
        if not directory.is_dir():
            raise AssertionError(f"Missing repository directory: {directory_name}")
        if not (directory / "README.md").is_file():
            raise AssertionError(
                f"Repository directory {directory_name} must contain README.md"
            )

    for relative in sorted(project_schema_files(ROOT) | {LESSON_SCHEMA_FILE}):
        if not (ROOT / relative).is_file():
            raise AssertionError(f"Missing canonical learning XML: {relative}")

    for retired in ("database_revision.json", "database_update_manifest.json"):
        if (ROOT / retired).exists():
            raise AssertionError(f"Retired Database artifact is still present: {retired}")


def validate_manifest_file(entry: dict[str, object], expected_prefix: str) -> Path:
    install_path = str(entry.get("path", ""))
    expected_hash = str(entry.get("sha256", ""))
    url = str(entry.get("url", ""))

    if not install_path.startswith(expected_prefix):
        raise AssertionError(
            f"Manifest path {install_path!r} does not belong to {expected_prefix!r}"
        )
    if len(expected_hash) != 64:
        raise AssertionError(f"Manifest path {install_path!r} has an invalid SHA-256")

    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc or not parsed.path:
        raise AssertionError(f"Manifest URL {url!r} must be repository-relative")
    source = (ROOT / parsed.path).resolve()
    if ROOT.resolve() not in source.parents:
        raise AssertionError(f"Manifest URL escapes repository root: {url!r}")
    if not source.is_file():
        raise AssertionError(f"Manifest URL points to missing file: {parsed.path}")

    actual_hash = file_hash(source)
    if actual_hash != expected_hash:
        raise AssertionError(
            f"Hash mismatch for {install_path}: manifest={expected_hash}, actual={actual_hash}"
        )

    query_hashes = parse_qs(parsed.query).get("kotomi_sha256", [])
    if query_hashes != [expected_hash]:
        raise AssertionError(
            f"Manifest URL hash for {install_path} must equal its sha256 field"
        )
    return source


def validate_xml_and_schemas() -> None:
    project_files = project_schema_files(ROOT)
    for relative in sorted(project_files | {LESSON_SCHEMA_FILE}):
        path = ROOT / relative
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            raise AssertionError(f"Malformed XML in {relative}: {exc}") from exc

        if relative == "dictionaries/verbs.xml":
            from validate_verb_subject_c21 import validate_category_a_deployment
            validate_category_a_deployment(root, load_json(
                ROOT / "docs/validation/verb_dictionary_proposals_c1.json"))

        if relative in project_files:
            if root.get("schema_version") != "2":
                raise AssertionError(f"{relative} must use project/pattern Schema 2")
        elif root.get("schema_version") != "4":
            raise AssertionError(
                f"{LESSON_SCHEMA_FILE} must use lesson catalog Schema 4"
            )


def validate_project_references(root: Path | None = None) -> None:
    root = ROOT if root is None else root
    expected = project_schema_files(root) | {LESSON_SCHEMA_FILE}
    actual = {"quiz_project.xml"} | {
        file.relative_to(root).as_posix()
        for directory in ("dictionaries", "grammar", "patterns", "lessons")
        for file in (root / directory).rglob("*") if file.is_file() and file.suffix.lower() == ".xml"
    }
    if expected != actual:
        raise AssertionError(f"XML inventory mismatch: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}")
    for entry in ET.parse(root / "quiz_project.xml").findall("./dictionaries/dictionary"):
        dictionary = ET.parse(root / entry.get("file")).getroot()
        if dictionary.tag != "dictionary" or dictionary.get("id") != entry.get("id"):
            raise AssertionError(f"Dictionary identity mismatch: {entry.get('file')}")
        if entry.get("schema") and dictionary.get("schema") and entry.get("schema") != dictionary.get("schema"):
            raise AssertionError(f"Dictionary schema mismatch: {entry.get('file')}")


def validate_content_grammar_boundary() -> None:
    """Grammar IDs resolve against Kotomi in its integration suite, not a duplicate registry here."""
    forbidden = {"form_catalogs", "agreement_catalogs", "noun_case_by_form", "polish_government",
                 "polish_noun_relations", "polish_clitics", "count_source_profiles",
                 "number_composition", "counter_composition_profiles", "counting_classes", "editor"}
    for path in ROOT.rglob("*.xml"):
        root = ET.parse(path).getroot()
        for node in root.iter():
            if node.tag in forbidden or "shared_target" in node.attrib:
                raise AssertionError(f"{path}: grammar definition {node.tag} does not belong in Content")
        if root.tag == "dictionary":
            for word in root.findall("./words/word"):
                if not all(word.get(key) for key in ("id", "translation", "kana")):
                    raise AssertionError(f"{path}: words must contain complete lexical data")
                if {"target_translation", "companion_translation"} & word.attrib.keys():
                    raise AssertionError(f"{path}: migrate legacy translations to contextual_translations")
                validate_contextual_translations(root.get("schema", ""), word)
                for role in word.findall("./usage/role"):
                    unavailable = role.get("government_unavailable")
                    if unavailable is not None and (
                        unavailable != "true" or role.get("government", "").strip()
                        or root.get("schema") != "verb"
                    ):
                        raise AssertionError(f"{path}: government_unavailable requires a verb role without a frame")
                for form in word.findall("./forms/form"):
                    validate_contextual_translations(root.get("schema", ""), form)
                    if not form.get("ref") or unexpected_word_form_attributes(form.attrib):
                        raise AssertionError(f"{path}: forms must reference a Kotomi grammar ID")
        if root.tag == "quiz_project":
            if not root.get("min_kotomi_version") or root.find("grammar") is not None:
                raise AssertionError(f"{path}: Content must declare its minimum Kotomi version")


def validate_composite_case_scopes() -> None:
    root = ET.parse(ROOT / "patterns" / "sentence_maps.xml").getroot()
    for pattern in root.findall("./sentence_patterns/sentence_pattern"):
        patterns = pattern.find("patterns")
        if patterns is None:
            continue
        case_scope = str(patterns.get("case_scope", "outer"))
        if case_scope not in {"outer", "embedded"}:
            pattern_id = str(pattern.get("id", "<missing>"))
            raise AssertionError(
                f"Sentence pattern {pattern_id} uses invalid case_scope: {case_scope}"
            )


def validate_lesson_references(root: Path | None = None) -> None:
    root = ROOT if root is None else root
    project_root = ET.parse(root / "quiz_project.xml").getroot()
    dictionary_files = {
        str(node.get("id", "")): str(node.get("file", ""))
        for node in project_root.findall("./dictionaries/dictionary")
    }
    dictionary_words: dict[str, set[str]] = {}
    for dictionary_id, relative in dictionary_files.items():
        if not dictionary_id or not relative:
            raise AssertionError("quiz_project.xml contains an incomplete dictionary entry")
        dictionary_root = ET.parse(root / relative).getroot()
        dictionary_words[dictionary_id] = {
            str(word.get("id", ""))
            for word in dictionary_root.findall("./words/word")
            if word.get("id")
        }

    lessons_root = ET.parse(root / LESSON_SCHEMA_FILE).getroot()
    for lesson in lessons_root.findall("./lessons/lesson"):
        lesson_id = str(lesson.get("id", "")) or "<missing>"
        for word in lesson.findall("word"):
            references = word.findall("dictionary_ref")
            ref = word.get("ref", "").strip()
            word_id = word.get("id", "").strip()
            if ref and not word_id and not references:
                continue
            if ref or not word_id or len(references) != 1:
                raise AssertionError(f"Invalid dictionary_ref in lesson {lesson_id}")
            reference = references[0]
            dictionary_id = str(reference.get("dictionary", ""))
            word_id = str(reference.get("word", ""))
            if dictionary_id not in dictionary_words:
                raise AssertionError(
                    f"Lesson {lesson_id} references unknown dictionary: {dictionary_id}"
                )
            if word_id not in dictionary_words[dictionary_id]:
                raise AssertionError(
                    f"Lesson {lesson_id} references missing word "
                    f"{dictionary_id}:{word_id}"
                )


def validate_quiz_filter_configuration(quiz):
    """Standalone publication schema check; slot semantics belong to Kotomi."""
    quick_groups = quiz.findall('quick_filters')
    if len(quick_groups) > 1 or any(node.tag != 'quick_filter' for group in quick_groups for node in group):
        raise AssertionError('Invalid quick_filters list')
    if any(set(group.attrib) - {'required'} for group in quick_groups):
        raise AssertionError('Unsupported Quick Filter group attributes')
    required = quick_groups[0].get('required', '').split() if quick_groups else []
    if len(required) != len(set(required)):
        raise AssertionError('Duplicate required Quick Filter group')
    for key in required:
        if not re.fullmatch(r'[a-z][a-z0-9_]*\.(type|ending|category|feature|role)', key):
            raise AssertionError('Invalid required Quick Filter group')
        if not any(key in [target + '.' + node.get('property', '') for target in (node.get('targets') or node.get('target') or '').split()]
                   and node.get('default_enabled') == 'true'
                   for node in quiz.findall('./quick_filters/quick_filter')):
            raise AssertionError('Required Quick Filter group needs an enabled default')
    if quick_groups and (quiz.get('filters') or quiz.findall('vocabulary_filters')):
        raise AssertionError('Do not mix Quick Filters and legacy definitions')
    quick_ids = set()
    for node in quiz.findall('./quick_filters/quick_filter'):
        identity = node.get('id', '')
        if not re.fullmatch(r'[a-z][a-z0-9_]*', identity) or identity in quick_ids:
            raise AssertionError('Quick Filter IDs must be unique')
        quick_ids.add(identity)
        if len(node) or set(node.attrib) - {'id', 'label', 'target', 'targets', 'property', 'values', 'default_enabled'}:
            raise AssertionError('Unsupported Quick Filter attributes')
        if not node.get('label', '').strip():
            raise AssertionError('Quick Filter name must not be empty')
        if ('target' in node.attrib) == ('targets' in node.attrib):
            raise AssertionError('Quick Filter needs either target or targets')
        targets = (node.get('targets') or node.get('target') or '').split()
        if not targets or (node.get('target') is not None and len(targets) != 1) or len(targets) != len(set(targets)) or any(target.startswith('target_') or not re.fullmatch(r'[a-z][a-z0-9_]*', target) for target in targets):
            raise AssertionError('Quick Filter target must be a vocabulary role')
        if node.get('property') not in {'type', 'ending', 'category', 'feature', 'role'}:
            raise AssertionError('Invalid Quick Filter property')
        if node.get('default_enabled', 'false') not in {'true', 'false'}:
            raise AssertionError('Invalid Quick Filter default')
        values = node.get('values', '').split()
        if not values or len(values) != len(set(values)) or any(
                v != v.casefold() or any(c in v for c in ',;=') for v in values):
            raise AssertionError('Invalid Quick Filter values')
    fields = (quiz.get('filters') or '').split()
    if len(fields) != len(set(fields)):
        raise AssertionError('Duplicate quiz filter')
    groups = quiz.findall('vocabulary_filters')
    if len(groups) > 1 or any(node.tag != 'filter' for group in groups for node in group):
        raise AssertionError('Invalid vocabulary_filters list')
    seen = set()
    for node in quiz.findall('./vocabulary_filters/filter'):
        key = node.get('key', '')
        if key in seen or len(node) or set(node.attrib) != {'key', 'allowed', 'defaults'}:
            raise AssertionError('Invalid or duplicate vocabulary filter')
        seen.add(key)
        if key not in fields:
            fields.append(key)
        allowed = (node.get('allowed') or '').split()
        defaults = (node.get('defaults') or '').split()
        if any(not values or len(values) != len(set(values)) or any(
                v != v.casefold() or any(c in v for c in ',;=') for v in values)
                for values in (allowed, defaults)):
            raise AssertionError('Vocabulary filter needs nonempty unique values')
        if not set(defaults) <= set(allowed):
            raise AssertionError('Vocabulary filter defaults must be allowed')
    if any(not re.fullmatch(r'[a-z][a-z0-9_]*\.(type|ending|category|feature|role)', key) for key in fields):
        raise AssertionError('Invalid quiz filter identifier')


def validate_sentence_quiz_references(root: Path | None = None) -> None:
    """Resolve declared and expanded composite IDs using pattern metadata only."""
    root = ROOT if root is None else root
    manifest = ET.parse(root / "quiz_project.xml").getroot()
    maps = manifest.find("sentence_maps")
    quizzes = manifest.find("sentence_quizzes")
    if maps is None or quizzes is None:
        raise AssertionError("Project requires sentence_maps and sentence_quizzes")
    patterns = ET.parse(root / maps.get("file")).getroot()
    definitions = {node.get("id"): node for node in patterns.findall("./sentence_patterns/sentence_pattern")}
    memo = {}

    def expanded(identifier, stack=()):
        if identifier in stack:
            raise AssertionError(f"Cyclic composite pattern reference: {identifier}")
        if identifier in memo:
            return memo[identifier]
        node = definitions.get(identifier)
        if node is None:
            for parent in definitions:
                if identifier.startswith(parent + " / ") and identifier in expanded(parent, stack):
                    return {identifier}
            raise AssertionError(f"Missing composite source pattern: {identifier}")
        embedded = node.find("patterns")
        if embedded is None:
            result = {identifier}
        else:
            result = {identifier + " / " + source
                      for child in embedded.findall("pattern")
                      for source in expanded(child.get("ref", ""), (*stack, identifier))}
        memo[identifier] = result
        return result

    seen = set()
    for path in (root / "quizzes").glob("*/app.json"):
        package = load_json(path)
        if package.get("enabled", True):
            seen.add(package["id"])
    for quiz in ET.parse(root / quizzes.get("file")).getroot().findall("./quiz"):
        identity = quiz.get("id", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", identity) or identity in seen:
            raise AssertionError(f"Invalid or duplicate sentence quiz id: {identity}")
        seen.add(identity)
        validate_quiz_filter_configuration(quiz)
        for reference in quiz.findall("./patterns/pattern"):
            identifier = reference.get("ref", "")
            if identifier in definitions:
                expanded(identifier)
                continue
            if not any(identifier.startswith(parent + " / ") and identifier in expanded(parent)
                       for parent in definitions):
                raise AssertionError(f"Quiz {quiz.get('id')} references missing pattern {identifier}")


def validate_noun_category_catalog(root: Path, manifest):
    references = manifest.findall("semantic_categories")
    if not references:
        return None  # Older Content uses the application's compatibility catalog.
    if len(references) != 1 or set(references[0].attrib) != {"file"} or len(references[0]):
        raise AssertionError("Invalid semantic category file reference")
    path = (root / references[0].get("file")).resolve()
    if not path.is_relative_to(root.resolve()):
        raise AssertionError("Semantic categories must be inside Content")
    catalog = ET.parse(path).getroot()
    if catalog.tag != "noun_categories" or catalog.attrib != {"schema_version": "2"}:
        raise AssertionError("Invalid noun category catalog")
    categories = {}
    for node in catalog:
        name = node.get("id", "")
        if node.tag != "category" or set(node.attrib) - {"id", "parent", "label", "selectable"} or len(node):
            raise AssertionError("Invalid noun category declaration")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise AssertionError("Invalid noun category identifier")
        if name in categories:
            raise AssertionError(f"Duplicate noun category {name}")
        if node.get("selectable", "true") not in {"true", "false"}:
            raise AssertionError("Invalid category selectable flag")
        categories[name] = node
    if not categories:
        raise AssertionError("Empty noun category catalog")
    completed = set()
    for name in categories:
        current, seen = name, set()
        while current and current not in completed:
            if current not in categories:
                raise AssertionError(f"Unknown noun category parent {current}")
            if current in seen:
                raise AssertionError(f"Cyclic noun category inheritance: {current}")
            seen.add(current)
            current = categories[current].get("parent", "")
        completed.update(seen)
    return categories


def validate_semantic_categories(root: Path | None = None) -> None:
    """Validate declared catalogs and memberships, independent of word inventory."""
    root = root or ROOT
    manifest = ET.parse(root / "quiz_project.xml").getroot()
    noun_catalog = validate_noun_category_catalog(root, manifest)
    catalogs_by_kind = {"noun": noun_catalog, "adverb": set()}
    for entry in manifest.findall("./dictionaries/dictionary"):
        dictionary = ET.parse(root / entry.get("file")).getroot()
        schema = dictionary.get("schema") or entry.get("schema")
        catalogs = dictionary.findall("categories")
        for catalog in catalogs:
            if (catalog.attrib or (catalog.text or "").strip()
                    or (catalog.tail or "").strip()
                    or any(node.tag != "category" or set(node.attrib) != {"id"}
                           or len(node) or (node.text or "").strip()
                           or (node.tail or "").strip() for node in catalog)):
                raise AssertionError("Invalid semantic category catalog entry")
        categories = [node.get("id", "") for node in dictionary.findall("./categories/category")]
        local = "categories" in entry.get("profile", "").split()
        if schema == "adverb" and entry.get("id") == "adverbs":
            catalogs_by_kind["adverb"].update(categories)
        if "placeholder" in entry.attrib:
            kind = entry.get("placeholder")
            validate_placeholder(kind, entry.get("id", ""), catalogs_by_kind)
            catalogs_by_kind[kind] = set(categories)
        if local and not categories:
            raise AssertionError("A categories profile requires a non-empty category catalog")
        if catalogs and schema != "adverb" and not local:
            raise AssertionError("Semantic category catalogs require adverb schema or categories profile")
        if len(catalogs) > 1 or len(categories) != len(set(categories)):
            raise AssertionError("Duplicate semantic category declaration")
        if any(not re.fullmatch(r"[a-z][a-z0-9_]*", value) for value in categories):
            raise AssertionError("Invalid semantic category identifier")
        for word in dictionary.findall("./words/word"):
            if noun_catalog is not None:
                used = set(word.get("target_categories", "").split())
                if word.get("category"):
                    used.add(word.get("category"))
                    if schema == "noun" and word.get("category") in noun_catalog and noun_catalog[word.get("category")].get("selectable", "true") != "true":
                        raise AssertionError("Noun uses nonselectable category")
                for node in word.findall("./usage/role"):
                    used.update(node.get("accepts", "").split())
                for node in word.findall("describes"):
                    used.update(node.get("categories", "").split())
                used.discard("*")
                if used - set(noun_catalog):
                    raise AssertionError(f"Unknown noun category on {entry.get('id')}/{word.get('id')}: {sorted(used-set(noun_catalog))}")
            values = word.get("categories", "").split()
            if values and schema != "adverb" and not local:
                raise AssertionError("Semantic memberships require adverb schema")
            if (schema == "adverb" or local) and word.get("category"):
                raise AssertionError("Adverbs use categories, not noun category")
            if len(values) != len(set(values)):
                raise AssertionError("Duplicate semantic category membership")
            if set(values) - set(categories):
                raise AssertionError(f"Unknown semantic category on {entry.get('id')}/{word.get('id')}")
    if noun_catalog is not None:
        validate_pattern_category_references(root, manifest, catalogs_by_kind)


# Extract only explicit category IDs from canonical property blocks. Invalid
# syntax, unsupported selector kinds, bindings and expansion belong to Kotomi's
# parser. In particular an adverb category is NOT a noun semantic category.
_CATEGORY_TOKEN = re.compile(
    r"\{\s*([a-z][a-z0-9_]*)(?:@[a-z][a-z0-9_]*)?\[([^{}\[\]]*)\]"
    r"(?:\.[a-z][a-z0-9_]*)*\s*\}"
)
_CATEGORY_PROPERTY = re.compile(r"\s*category\s*:\s*([a-z][a-z0-9_]*)\s*")


def validate_pattern_category_references(root, manifest, catalogs_by_kind):
    maps = manifest.find("sentence_maps")
    if maps is None:
        return  # Dictionary-only fixtures/legacy manifests have no pattern file.
    patterns = ET.parse(root / maps.get("file")).getroot()
    catalogs = catalogs_by_kind
    # Composite templates share sentence_pattern nodes with simple patterns.
    # Validate their own question/answer tokens; never expand referenced patterns.
    for pattern in patterns.findall("./sentence_patterns/sentence_pattern"):
        for field in ("question", "answer"):
            for kind, properties in _CATEGORY_TOKEN.findall(pattern.findtext(field, "")):
                for item in properties.split(","):
                    match = _CATEGORY_PROPERTY.fullmatch(item)
                    if match is not None and kind in catalogs and match[1] not in catalogs[kind]:
                        raise AssertionError(
                            f"Pattern {pattern.get('id', '<missing>')} {field}: "
                            f"unknown {kind} category '{match[1]}'"
                        )


def validate_context_references(root: Path | None = None) -> None:
    """Check lexical references without depending on the application's engine."""
    root = ROOT if root is None else root
    manifest = ET.parse(root / "quiz_project.xml").getroot()
    dictionaries = {
        node.get("id"): {word.get("id") for word in ET.parse(root / node.get("file")).getroot().findall("./words/word")}
        for node in manifest.findall("./dictionaries/dictionary")
    }
    contexts = ET.parse(root / "grammar/contexts.xml").getroot()
    for option in contexts.findall("./context/option"):
        dictionary, word = option.get("dictionary", ""), option.get("word", "")
        if bool(dictionary) != bool(word):
            raise AssertionError("Context reference requires dictionary and word together")
        if dictionary:
            if option.get("kana") or option.get("translation"):
                raise AssertionError("Context reference cannot mix inline lexical text")
            if word not in dictionaries.get(dictionary, set()):
                raise AssertionError(f"Context references missing word {dictionary}:{word}")
        elif option.get("kana_suffix") or option.get("translation_suffix"):
            raise AssertionError("Context suffixes require a word reference")


def validate_counting_data() -> None:
    """Validate the complete Schema 2 counting acceptance inventory."""

    numbers = ET.parse(ROOT / "dictionaries" / "numbers.xml").getroot()
    counters = ET.parse(ROOT / "dictionaries" / "counters.xml").getroot()
    nouns = ET.parse(ROOT / "dictionaries" / "nouns.xml").getroot()
    from validate_verb_subject_c21 import validate_hitori_retirement
    validate_hitori_retirement(nouns, counters)
    interrogatives = ET.parse(
        ROOT / "dictionaries" / "interrogatives.xml"
    ).getroot()
    counting_grammar = ET.parse(ROOT / "grammar" / "counting.xml").getroot()

    if counting_grammar.get("source_language"):
        raise AssertionError("Content counter bindings are not source grammar")
    number_values: dict[int, str] = {}
    for word in numbers.findall("./words/word"):
        word_id = str(word.get("id", ""))
        try:
            value = int(str(word.get("value", "")))
        except ValueError as exc:
            raise AssertionError(f"Number {word_id} has invalid value") from exc
        if value in number_values:
            raise AssertionError(f"Duplicate number value: {value}")
        number_values[value] = word_id
    missing_values = (set(range(1, 11)) | {20}) - set(number_values)
    if missing_values:
        raise AssertionError(
            f"Counting numbers are missing values: {sorted(missing_values)}"
        )

    quantity_sources = {
        str(word.get("quantity_symbol", "")): str(word.get("id", ""))
        for word in interrogatives.findall("./words/word")
        if word.get("quantity_symbol")
    }
    if quantity_sources.get("how_many") != "how_many":
        raise AssertionError(
            "Interrogative how_many must expose quantity_symbol='how_many'"
        )

    class_ids = {
        str(node.get("ref", ""))
        for node in counting_grammar.findall("./counter_bindings/class")
    }
    required_classes = {
        "person", "small_animal", "long_object", "flat_object",
        "bound_volume", "machine", "small_object",
    }
    if not required_classes.issubset(class_ids):
        raise AssertionError(
            "Missing counting classes: "
            + ", ".join(sorted(required_classes - class_ids))
        )

    counter_words = {
        str(word.get("id", "")): word
        for word in counters.findall("./words/word")
    }
    if any(word.find("./counts") is not None for word in counter_words.values()):
        raise AssertionError(
            "Counter compatibility must be defined only in counting.xml"
        )
    required_counters = {
        "nin", "hiki", "hon", "mai", "satsu", "dai", "ko",
        "ji", "fun", "sai", "kai", "kai_times",
    }
    if not required_counters.issubset(counter_words):
        raise AssertionError(
            "Missing counters: "
            + ", ".join(sorted(required_counters - set(counter_words)))
        )
    counters_by_class: dict[str, set[str]] = {}
    defaults_by_class: dict[str, str] = {}
    for class_node in counting_grammar.findall("./counter_bindings/class"):
        class_id = str(class_node.get("ref", ""))
        refs = [
            str(counter.get("ref", ""))
            for counter in class_node.findall("./counter")
        ]
        default_counter = str(class_node.get("default_counter", ""))
        if not refs:
            raise AssertionError(f"Counting class {class_id} has no counters")
        if len(refs) != len(set(refs)):
            raise AssertionError(
                f"Counting class {class_id} repeats a counter reference"
            )
        if default_counter not in refs:
            raise AssertionError(
                f"Counting class {class_id} has invalid default counter"
            )
        unknown = set(refs) - set(counter_words)
        if unknown:
            raise AssertionError(
                f"Counting class {class_id} references unknown counters: "
                + ", ".join(sorted(unknown))
            )
        counters_by_class[class_id] = set(refs)
        defaults_by_class[class_id] = default_counter
    for counter_id in required_counters:
        word = counter_words[counter_id]
        composition = word.find("./composition")
        if (
            composition is None
            or not composition.get("profile")
        ):
            raise AssertionError(
                f"Counter {counter_id} needs a valid composition profile"
            )
        if counter_id == "kai_times":
            continue
        identities = {
            ("number", str(node.get("number")))
            if node.get("number") is not None
            else ("symbol", str(node.get("symbol")))
            for node in word.findall("./quantity_realizations/realization")
        }
        required = {("number", str(value)) for value in range(1, 11)}
        required.add(("symbol", "how_many"))
        if not required.issubset(identities):
            raise AssertionError(
                f"Counter {counter_id} lacks required 1..10/how_many data"
            )
    sai_twenty = counter_words["sai"].find(
        "./quantity_realizations/realization[@number='20']"
    )
    if sai_twenty is None or sai_twenty.get("kana") != "はたち":
        raise AssertionError("Counter sai must realize 20 exactly as はたち")
    kai_times = counter_words.get("kai_times")
    kai_times_composition = (
        kai_times.find("./composition") if kai_times is not None else None
    )
    if (
        kai_times_composition is None
        or kai_times_composition.get("profile") != "kai_times"
    ):
        raise AssertionError(
            "Counter kai_times must use its dedicated composition profile"
        )
    kai_times_hundred = (
        kai_times.find(
            "./quantity_realizations/realization[@number='100']"
        )
        if kai_times is not None else None
    )
    if (
        kai_times_hundred is None
        or kai_times_hundred.get("kana") != "ひゃっかい"
        or kai_times_hundred.get("kanji") != "百回"
        or kai_times_hundred.get("romaji") != "hyakkai"
    ):
        raise AssertionError(
            "Counter kai_times must realize 100 exactly as ひゃっかい / 百回"
        )
    kai_times_question = (
        kai_times.find(
            "./quantity_realizations/realization[@symbol='how_many']"
        )
        if kai_times is not None else None
    )
    if (
        kai_times_question is None
        or kai_times_question.get("kana") != "なんかい"
        or kai_times_question.get("kanji") != "何回"
    ):
        raise AssertionError(
            "Counter kai_times must realize how_many as なんかい / 何回"
        )

    counted_classes: set[str] = set()
    for word in nouns.findall("./words/word"):
        counting = word.find("./counting")
        if counting is None:
            continue
        classes = set(str(counting.get("classes", "")).split())
        unknown = classes - class_ids
        if unknown:
            raise AssertionError(
                f"Noun {word.get('id')} uses unknown counting classes: "
                + ", ".join(sorted(unknown))
            )
        counted_classes.update(classes)
        preferred = str(counting.get("preferred_counter", ""))
        defaults = {
            defaults_by_class[class_id]
            for class_id in classes
            if defaults_by_class.get(class_id)
        }
        if len(defaults) > 1 and not preferred:
            raise AssertionError(
                f"Noun {word.get('id')} has ambiguous class defaults and "
                "must declare preferred_counter"
            )
        compatible = set().union(*(
            counters_by_class.get(class_id, set()) for class_id in classes
        )) if classes else set()
        if preferred and preferred not in compatible:
            raise AssertionError(
                f"Noun {word.get('id')} uses incompatible preferred counter {preferred}"
            )
        if counting.find("./source_forms/form[@profile='one']") is not None:
            raise AssertionError(
                f"Noun {word.get('id')} duplicates one instead of noun_case fallback"
            )
    if not required_classes.issubset(counted_classes):
        raise AssertionError(
            "No noun example for classes: "
            + ", ".join(sorted(required_classes - counted_classes))
        )


def validate_content_manifest() -> None:
    revision = load_json(ROOT / "content_revision.json")
    manifest = load_json(ROOT / "content_update_manifest.json")

    if revision.get("format") != 1:
        raise AssertionError("Content revision metadata must use format 1")
    revision_number = revision.get("revision")
    if (
        not isinstance(revision_number, int)
        or isinstance(revision_number, bool)
        or revision_number <= 0
    ):
        raise AssertionError("Content revision must be a positive integer")
    if manifest.get("revision") != revision_number:
        raise AssertionError(
            "Content manifest revision must match content_revision.json"
        )

    expected_format = 4 if revision_number >= 76 else (3 if revision_number >= 64 else (2 if revision_number >= 63 else 1))
    if type(manifest.get("format")) is not int or manifest["format"] != expected_format:
        raise AssertionError("Content 63 requires format 2, 64 to 75 require format 3 and 76+ require format 4")
    project = ET.parse(ROOT / "quiz_project.xml")
    registered = project.find("./dictionaries/dictionary[@placeholder]")
    profiled = project.find("./dictionaries/dictionary[@profile]")
    if registered is not None and expected_format != 4:
        raise AssertionError("Declared placeholders require Content manifest format 4")
    minimum = "1.1.19" if profiled is not None else ("1.1.18" if registered is not None else "1.1.16")
    if expected_format == 4 and manifest.get("min_app_version") != minimum:
        raise AssertionError(f"Content manifest format 4 requires Kotomi {minimum} or newer")

    entries = manifest.get("files")
    if not isinstance(entries, list):
        raise AssertionError("Content manifest files must be a list")
    install_paths = [
        str(entry.get("path", ""))
        for entry in entries
        if isinstance(entry, dict)
    ]
    if len(install_paths) != len(entries):
        raise AssertionError("Content manifest file entries must be objects")
    sources = project_schema_files(ROOT) | {LESSON_SCHEMA_FILE, "content_revision.json"}
    expected_order = sorted(("data/" + path for path in sources), key=str.casefold)
    if install_paths != expected_order:
        raise AssertionError(
            "Content manifest must contain the complete declarative project "
            f"snapshot in canonical order: {expected_order}"
        )

    for entry in entries:
        source = validate_manifest_file(entry, "data/")
        if source != (ROOT / entry["path"].removeprefix("data/")).resolve():
            raise AssertionError(f"Content URL does not match install path: {entry['path']}")


def package_files(package_dir: Path) -> set[Path]:
    return {
        path.resolve()
        for path in package_dir.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def validate_quiz_manifest() -> None:
    manifest = load_json(ROOT / "quiz_update_manifest.json")
    if manifest.get("format") != 1 or manifest.get("channel") != "quizzes":
        raise AssertionError("Quiz manifest must use format 1 and channel 'quizzes'")

    packages = manifest.get("packages")
    entries = manifest.get("files")
    if not isinstance(packages, list) or not isinstance(entries, list):
        raise AssertionError("Quiz manifest packages/files must be lists")

    package_dirs = {
        path.name: path
        for path in (ROOT / "quizzes").iterdir()
        if path.is_dir()
    }
    package_ids = {
        str(package.get("id", ""))
        for package in packages
        if isinstance(package, dict)
    }
    if package_ids != set(package_dirs):
        raise AssertionError(
            "Quiz package catalog must exactly match public quizzes/* directories"
        )

    catalog_paths: set[str] = set()
    for raw_package in packages:
        if not isinstance(raw_package, dict):
            raise AssertionError("Quiz package entries must be objects")
        package_id = str(raw_package.get("id", ""))
        if not package_id:
            raise AssertionError("Quiz package id cannot be empty")
        package_dir = package_dirs[package_id]
        descriptor_path = package_dir / "app.json"
        if not descriptor_path.is_file():
            raise AssertionError(f"Quiz package {package_id} is missing app.json")
        descriptor = load_json(descriptor_path)
        if descriptor.get("id") != package_id:
            raise AssertionError(f"Quiz descriptor id mismatch for {package_id}")
        for field in ("version", "quiz_api", "min_app_version", "kind"):
            if descriptor.get(field) != raw_package.get(field):
                raise AssertionError(
                    f"Quiz package {package_id} catalog field {field} "
                    "does not match app.json"
                )
        if descriptor.get("kind") != "python":
            raise AssertionError(f"Unsupported public quiz package kind: {package_id}")

        entrypoint = str(descriptor.get("entrypoint", ""))
        if not entrypoint or not (package_dir / entrypoint).is_file():
            raise AssertionError(f"Quiz package {package_id} has a missing entrypoint")
        raw_files = raw_package.get("files")
        if not isinstance(raw_files, list):
            raise AssertionError(f"Quiz package {package_id} files must be a list")
        declared = {str(value) for value in raw_files}
        actual = {
            "apps/" + path.relative_to(ROOT / "quizzes").as_posix()
            for path in package_files(package_dir)
        }
        if declared != actual:
            raise AssertionError(
                f"Quiz package {package_id} inventory mismatch, "
                f"missing={sorted(actual - declared)}, extra={sorted(declared - actual)}"
            )
        catalog_paths.update(declared)
        for python_file in sorted(package_dir.rglob("*.py")):
            compile(python_file.read_text(encoding="utf-8"), str(python_file), "exec")

    manifest_paths: set[str] = set()
    for raw_entry in entries:
        if not isinstance(raw_entry, dict):
            raise AssertionError("Quiz manifest file entries must be objects")
        install_path = str(raw_entry.get("path", ""))
        if install_path in manifest_paths:
            raise AssertionError(f"Duplicate Quiz manifest path: {install_path}")
        if not install_path.startswith("apps/"):
            raise AssertionError(
                f"Quiz manifest may contain executable packages only: {install_path}"
            )
        manifest_paths.add(install_path)
        source = validate_manifest_file(raw_entry, "apps/")
        if not source.relative_to(ROOT).as_posix().startswith("quizzes/"):
            raise AssertionError(
                f"Quiz package URL must resolve below quizzes/: {install_path}"
            )

    if manifest_paths != catalog_paths:
        raise AssertionError("Quiz manifest must contain exactly its package files")
    ordered_paths = [str(entry["path"]) for entry in entries]
    if ordered_paths != sorted(ordered_paths):
        raise AssertionError("Quiz manifest file entries must be sorted by install path")


def main() -> None:
    validate_repository_layout()
    validate_xml_and_schemas()
    validate_project_references()
    validate_content_grammar_boundary()
    validate_composite_case_scopes()
    validate_lesson_references()
    validate_sentence_quiz_references()
    validate_context_references()
    validate_semantic_categories()
    validate_counting_data()
    validate_content_manifest()
    validate_quiz_manifest()
    print("Kotomi-Data validation passed")


if __name__ == "__main__":
    main()
