"""Publication inventory v1. The repository checkout is never a fixture."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET


class ProjectInventoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        source = Path(__file__).resolve().parents[1] / "tools/validate_repository.py"
        spec = importlib.util.spec_from_file_location("fixture_validator", source)
        self.validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.validator)
        self.validator.ROOT = self.root
        self.project = ET.fromstring("""
            <quiz_project schema_version="2" min_kotomi_version="1.1.16">
              <dictionaries/>
              <semantic_categories file="grammar/categories.xml"/>
              <contexts file="grammar/contexts.xml"/>
              <counting file="grammar/counting.xml"/>
              <sentence_maps file="patterns/sentence_maps.xml"/>
              <sentence_quizzes file="patterns/sentence_quizzes.xml"/>
            </quiz_project>""")
        for node in self.project.findall("./*[@file]"):
            self.write(node.get("file"), ET.Element(node.tag, schema_version="2"))
        self.write("lessons/lessons.xml", ET.Element("lesson_catalog", schema_version="4"))
        self.add_dictionary("greeting", "dictionaries/greeting.xml")
        (self.root / "content_revision.json").write_text('{"format":1,"revision":1}')

    def write(self, name, element):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(element).write(path, encoding="utf-8")

    def add_dictionary(self, kind, path):
        ET.SubElement(self.project.find("dictionaries"), "dictionary", id=kind, schema=kind, file=path)
        self.write("quiz_project.xml", self.project)
        self.write(path, ET.Element("dictionary", id=kind, schema=kind, schema_version="2"))

    def publish(self):
        entries = []
        paths = [*self.root.rglob("*.xml"), self.root / "content_revision.json"]
        for path in sorted(paths, key=lambda p: p.as_posix().casefold()):
            name = path.relative_to(self.root).as_posix()
            digest = self.validator.file_hash(path)
            entries.append(dict(path="data/" + name, sha256=digest, url=name + "?kotomi_sha256=" + digest))
        (self.root / "content_update_manifest.json").write_text(json.dumps(dict(format=1, revision=1, files=entries)))

    def test_declaration_requires_unique_name_and_compatible_client(self):
        self.add_dictionary("other", "dictionaries/other.xml")
        first, second = self.project.findall("./dictionaries/dictionary")
        first.set("placeholder", "salutation")
        for kind in ("salutation", "bad.name", "question", "target_x", "", "verb", "relative", "noun", "adverb"):
            with self.subTest(kind=kind), self.assertRaisesRegex(AssertionError, "placeholder"):
                second.set("placeholder", kind)
                self.write("quiz_project.xml", self.project)
                self.validator.project_schema_files(self.root)
        second.set("placeholder", "another")
        self.write("quiz_project.xml", self.project)
        self.publish()
        with self.assertRaisesRegex(AssertionError, "format 4"):
            self.validator.validate_content_manifest()
        (self.root / "content_revision.json").write_text('{"format":1,"revision":80}')
        self.publish()
        path = self.root / "content_update_manifest.json"
        manifest = json.loads(path.read_text())
        manifest.update(format=4, revision=80, min_app_version="1.1.16")
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(AssertionError, "1.1.18"):
            self.validator.validate_content_manifest()
        manifest.update(min_app_version="1.1.18")
        path.write_text(json.dumps(manifest))
        self.validator.validate_content_manifest()

    def test_capability_flags_and_release_gate(self):
        entry = self.project.find("./dictionaries/dictionary")
        entry.set("profile", "categories")
        self.write("quiz_project.xml", self.project)
        with self.assertRaisesRegex(AssertionError, "profile"):
            self.validator.project_schema_files(self.root)
        entry.set("placeholder", "salute")
        for value in ("unknown", "", "agreement agreement"):
            entry.set("profile", value)
            self.write("quiz_project.xml", self.project)
            with self.assertRaisesRegex(AssertionError, "profile"):
                self.validator.project_schema_files(self.root)
        entry.set("profile", "agreement features")
        self.write("quiz_project.xml", self.project)
        (self.root / "content_revision.json").write_text('{"format":1,"revision":80}')
        self.publish()
        path = self.root / "content_update_manifest.json"
        manifest = json.loads(path.read_text())
        manifest.update(format=4, revision=80, min_app_version="1.1.18")
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(AssertionError, "1.1.19"):
            self.validator.validate_content_manifest()
        manifest.update(min_app_version="1.1.19")
        path.write_text(json.dumps(manifest))
        self.validator.validate_content_manifest()

    def test_inventory_accepts_new_types_and_rejects_an_outdated_manifest(self):
        self.publish()
        self.validator.validate_project_references()
        self.validator.validate_content_manifest()
        self.add_dictionary("courtesy", "dictionaries/custom/courtesy.xml")
        self.validator.validate_project_references()
        with self.assertRaisesRegex(AssertionError, "canonical order"):
            self.validator.validate_content_manifest()
        self.publish()
        self.validator.validate_content_manifest()
        self.validator.validate_xml_and_schemas()
        self.validator.validate_content_grammar_boundary()

    def test_existing_dictionary_binding_cannot_be_overwritten(self):
        self.add_dictionary("adverbs", "dictionaries/adverbs.xml")
        self.project.find("./dictionaries/dictionary[@id='adverbs']").set("placeholder", "custom")
        self.write("quiz_project.xml", self.project)
        with self.assertRaisesRegex(AssertionError, "reserved"):
            self.validator.project_schema_files(self.root)

    def test_grammar_boundary_also_covers_xml_outside_publication(self):
        self.write("examples/other.xml", ET.Element("form_catalogs"))
        with self.assertRaisesRegex(AssertionError, "grammar definition"):
            self.validator.validate_content_grammar_boundary()

    def test_unregistered_or_missing_file(self):
        self.write("dictionaries/other.xml", ET.Element("dictionary"))
        with self.assertRaisesRegex(AssertionError, "other.xml"):
            self.validator.validate_project_references()
        (self.root / "dictionaries/other.xml").unlink()
        (self.root / "dictionaries/greeting.xml").unlink()
        with self.assertRaisesRegex(AssertionError, "greeting.xml"):
            self.validator.validate_project_references()

    def test_duplicate_or_nonportable_name(self):
        node = ET.SubElement(self.project.find("dictionaries"), "dictionary")
        for kind, path in [("greeting", "dictionaries/other.xml"), ("a", "dictionaries/GREETING.xml"),
                           ("b", "dictionaries/../outside.xml"), ("c", "dictionaries/./x.xml")]:
            with self.subTest(path=path):
                node.attrib.update(id=kind, file=path)
                self.write("quiz_project.xml", self.project)
                with self.assertRaisesRegex(AssertionError, "Invalid or duplicate"):
                    self.validator.validate_project_references()

    def test_profiles_share_the_menu_with_enabled_packages_only(self):
        descriptor = self.root / "quizzes/demo/app.json"
        descriptor.parent.mkdir(parents=True)
        descriptor.write_text('{"id":"demo","enabled":true}')
        for identity, valid in (("demo", False), ("lesson-1", True), ("Bad name", False)):
            with self.subTest(identity=identity):
                tree = ET.Element("sentence_quizzes")
                ET.SubElement(tree, "quiz", id=identity)
                self.write("patterns/sentence_quizzes.xml", tree)
                if valid:
                    self.validator.validate_sentence_quiz_references(self.root)
                else:
                    with self.assertRaisesRegex(AssertionError, "quiz id"):
                        self.validator.validate_sentence_quiz_references(self.root)
        descriptor.write_text('{"id":"demo","enabled":false}')
        tree[0].set("id", "demo")
        self.write("patterns/sentence_quizzes.xml", tree)
        self.validator.validate_sentence_quiz_references(self.root)

    def test_identity_matches_registration(self):
        for attribute in ("id", "schema"):
            with self.subTest(attribute=attribute):
                root = ET.Element("dictionary", id="greeting", schema="greeting")
                root.set(attribute, "other")
                self.write("dictionaries/greeting.xml", root)
                with self.assertRaisesRegex(AssertionError, "mismatch"):
                    self.validator.validate_project_references()
