import unittest
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from unittest.mock import Mock
import json
from app import select_recent, validate, generate, render

class Tests(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)
        self.rows = [dict(source='TechCrunch', title=f'Story {i}', url=f'https://example.com/{i}', date=self.now.isoformat(), summary='Demo') for i in range(5)]
        self.candidates = select_recent(self.rows, self.now)
        self.items = [dict(article_id=a['id'], summary='Demo summary', post_idea='Create an explainer') for a in self.candidates]
    def test_filter(self):
        old = dict(self.rows[0], title='Old', url='https://example.com/old', date=(self.now-timedelta(days=7)).isoformat())
        self.assertEqual(len(select_recent(self.rows+[self.rows[0],old], self.now)),5)
    def test_invalid_id(self):
        with self.assertRaises(ValueError):
            validate({'items':[dict(self.items[0],article_id=999)]+self.items[1:]},self.candidates)
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            validate({'items':[self.items[0]]*5},self.candidates)
    def test_generate(self):
        client=Mock()
        client.chat.completions.create.return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps({'items':self.items})))])
        self.assertEqual(generate(client,self.candidates,'demo','brand'),self.items)
    def test_render(self):
        report=render(self.items,self.candidates,'2026-12-12','brand',[])
        self.assertEqual(report.count('\n- **'),5)
        self.assertIn('https://example.com/0',report)

if __name__ == '__main__': unittest.main()
