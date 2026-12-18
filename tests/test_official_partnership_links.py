import unittest
from pathlib import Path
from html.parser import HTMLParser


class PartnershipCardParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.links = []
        self.paragraphs = []
        self.card_count = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'section':
            if attributes.get('id') == 'parcerias-oficiais':
                self.card_count += 1
                self.depth = 1
            elif self.depth:
                self.depth += 1
                self.paragraphs.append(attributes.get('lang'))
        elif self.depth and tag == 'a':
            self.links.append((attributes.get('href'), attributes.get('hreflang')))

    def handle_endtag(self, tag):
        if self.depth and tag == 'section':
            self.depth -= 1


class OfficialLinksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.markup = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8')
        cls.card = PartnershipCardParser()
        cls.card.feed(cls.markup)

    def test_only_authoritative_shortcuts_and_existing_contact(self):
        self.assertEqual(self.card.card_count, 1)
        self.assertEqual(self.card.links, [
            ('https://asf.surf/parcerias/', 'pt-BR'),
            ('https://asf.surf/beneficios/', 'pt-BR'),
            ('https://asf.surf/parcerias/en/', 'en'),
            ('https://asf.surf/beneficios/en/', 'en'),
            ('mailto:asf.surffeminino@gmail.com', None),
        ])

    def test_mixed_language_content_marked_without_script(self):
        self.assertEqual(self.card.paragraphs, ['pt-BR', 'en'])
        self.assertIn('id="official-pt">Português', self.markup)
        self.assertIn('id="official-en">English', self.markup)

    def test_old_commercial_duplicate_not_rendered(self):
        for name in ('Surferinhas Surf Trip', 'TPM — Todas Para o Mar', 'Carve 1080 Graus', 'ASF5OFF'):
            self.assertNotIn(name, self.markup)
