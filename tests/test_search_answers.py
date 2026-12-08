import unittest
from unittest.mock import patch
from home_catalog import catalog
from template_engine import render

class SearchAnswerTest(unittest.TestCase):
    def test_budget_counts_only_usd_below_five(self):
        def plan(model, price, currency):
            return dict(model=model, monthly_usd=price, currency=currency,
                        cpu='1 vCPU', memory='1 GB', storage='10 GB',
                        price_note='Published rate', checked_at='2026-12-08')
        data = {'providers': [
            {'name': 'A', 'plans': [plan('a', '4.99', 'USD'), plan('b', '5', 'USD')]},
            {'name': 'B', 'plans': [plan('c', '1', 'EUR')]},
            {'name': 'C', 'plans': [plan('d', '2', 'USD')]},
            {'name': 'Excluded', 'plans': [plan('e', '0.99', 'USD')]},
        ]}
        with patch('home_catalog.rows_of', side_effect=lambda p: p['plans']):
            result = catalog(data, {'A': '', 'B': '', 'C': ''}, [])
        self.assertEqual(result['plan_count'], 4)
        self.assertIn('2 published USD plans from 2 providers', result['budget_answer'])
        html = render('index.html', **result, deal_section='', provider_grid='', structured_data='')
        self.assertIn('under $5', html)
        self.assertIn('does not benchmark application performance', html)
        self.assertIn('id="buying-questions"', html)

    def test_no_published_usd_rates(self):
        result = catalog({'providers': []}, {}, [])
        self.assertEqual(result['plan_count'], 0)
        self.assertIn('No currently published USD plan', result['budget_answer'])

if __name__ == '__main__':
    unittest.main()
