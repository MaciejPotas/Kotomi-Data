"""Published contextual-translation XML contract with independent fixtures."""
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from validate_repository import validate_contextual_translations, unexpected_word_form_attributes


class ContextualTranslationTests(unittest.TestCase):
    def test_optional_context_and_agreement(self):
        for schema, xml in (
            ('verb', '<form ref="dictionary"/>'),
            ('adjective', '<form ref="dictionary"/>'),
            ('verb', '<form><contextual_translations><translation roles="object" value="piszę"/>'
             '<translation roles="target" value="piszę"/><translation roles="location" fallback="base"/>'
             '</contextual_translations></form>'),
            ('verb', '<form ref="dictionary"><contextual_translations>'
             '<translation roles="object" value="piszę"><agreement_translations>'
             '<translation class="feminine" value="pisze"/></agreement_translations>'
             '</translation></contextual_translations></form>'),
        ):
            with self.subTest(schema=schema, xml=xml):
                form = ET.fromstring(xml)
                self.assertEqual(unexpected_word_form_attributes(form.attrib), set())
                validate_contextual_translations(schema, form)

    def test_rejects_bad_schema_empty_value_and_conflicting_contexts(self):
        for schema, items in (
            ('adjective', '<translation roles="object" value="piszę"/>'),
            ('verb', '<translation roles="object" value=" "/>'),
            ('verb', '<translation roles="object" value="piszę"/><translation roles="target" value="napiszę"/>'),
            ('verb', '<translation roles="object object" value="piszę"/>'),
            ('verb', '<translation roles="object" fallback="typo"/>'),
        ):
            with self.subTest(schema=schema, items=items):
                form = ET.fromstring('<form><contextual_translations>' + items + '</contextual_translations></form>')
                with self.assertRaises(AssertionError):
                    validate_contextual_translations(schema, form)
        for legacy in ('target_translation', 'companion_translation'):
            self.assertEqual(unexpected_word_form_attributes({'ref': 'dictionary', legacy: 'piszę'}), {legacy})
