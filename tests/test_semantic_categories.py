"""Catalog validation with a tiny independent XML fixture, no shipped words."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from test_lexical_reference_validation import validator


class SemanticCategoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'quiz_project.xml').write_text('<quiz_project><dictionaries><dictionary id="adverbs" file="adverbs.xml" schema="adverb"/></dictionaries></quiz_project>')
        self.dictionary = ET.fromstring('<dictionary schema="adverb"><categories><category id="frequency"/><category id="custom"/></categories><words><word id="sample" categories="frequency custom"/><word id="legacy"/></words></dictionary>')

    def validate(self):
        ET.ElementTree(self.dictionary).write(self.root / 'adverbs.xml')
        validator.validate_semantic_categories(self.root)

    def test_valid_multi_category_and_legacy(self):
        self.validate()

    def test_custom_profile_catalog_and_pattern_references(self):
        project = ET.fromstring('<quiz_project><dictionaries><dictionary id="actions" file="adverbs.xml" '
                                'schema="expression" placeholder="action" profile="categories"/>'
                                '</dictionaries><sentence_maps file="maps.xml"/></quiz_project>')
        ET.ElementTree(project).write(self.root / "quiz_project.xml")
        self.dictionary.set("schema", "expression")
        self.validate()
        for value in ("frequency", "missing"):
            (self.root / "maps.xml").write_text(
                "<sentence_maps><sentence_patterns><sentence_pattern><question>"
                "{action@a[category:" + value + "].translation}</question>"
                "</sentence_pattern></sentence_patterns></sentence_maps>")
            if value == "frequency":
                validator.validate_pattern_category_references(self.root, project, {"action": {"frequency"}})
            else:
                with self.assertRaisesRegex(AssertionError, "unknown action category"):
                    validator.validate_pattern_category_references(self.root, project, {"action": {"frequency"}})
        self.dictionary.remove(self.dictionary.find("categories"))
        with self.assertRaisesRegex(AssertionError, "non-empty"):
            self.validate()

    def test_unknown_membership(self):
        self.dictionary.find('./words/word').set('categories', 'missing')
        with self.assertRaisesRegex(AssertionError, 'Unknown semantic'): self.validate()

    def test_profile_cannot_replace_builtin_catalog(self):
        project = ET.fromstring('<quiz_project><dictionaries><dictionary id="actions" file="adverbs.xml" '
                                'schema="expression" profile="categories"/></dictionaries></quiz_project>')
        self.dictionary.set("schema", "expression")
        for kind in ("noun", "adverb"):
            project.find("./dictionaries/dictionary").set("placeholder", kind)
            ET.ElementTree(project).write(self.root / "quiz_project.xml")
            with self.subTest(kind=kind), self.assertRaisesRegex(AssertionError, "reserved"):
                self.validate()

    def test_duplicate_membership(self):
        self.dictionary.find('./words/word').set('categories', 'frequency frequency')
        with self.assertRaisesRegex(AssertionError, 'Duplicate semantic'): self.validate()

    def test_duplicate_declaration(self):
        ET.SubElement(self.dictionary.find('categories'), 'category', id='frequency')
        with self.assertRaisesRegex(AssertionError, 'Duplicate semantic'): self.validate()

    def test_invalid_id(self):
        self.dictionary.find('./categories/category').set('id', 'bad value')
        with self.assertRaisesRegex(AssertionError, 'Invalid semantic'): self.validate()

    def test_noun_catalog_cannot_be_reused(self):
        self.dictionary.set('schema', 'noun')
        with self.assertRaisesRegex(AssertionError, 'require adverb'): self.validate()

    def test_singular_category_rejected(self):
        self.dictionary.find('./words/word').set('category', 'frequency')
        with self.assertRaisesRegex(AssertionError, 'Adverbs use categories'): self.validate()

    def test_old_dictionary_without_catalog(self):
        self.dictionary.remove(self.dictionary.find('categories'))
        self.dictionary.find('./words/word').attrib.pop('categories')
        self.validate()

    def test_text_and_tail_rejected_but_whitespace_allowed(self):
        for path in ('categories', './categories/category'):
            for field in ('text', 'tail'):
                with self.subTest(path=path, field=field):
                    node = self.dictionary.find(path)
                    setattr(node, field, 'unexpected text')
                    with self.assertRaisesRegex(AssertionError, 'Invalid semantic'):
                        self.validate()
                    setattr(node, field, '\n  \t')
                    self.validate()
