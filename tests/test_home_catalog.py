import unittest
from decimal import Decimal
from home_catalog import catalog, featured_deals

def plan(model, price, currency='USD', note='Standard published monthly rate'):
    return dict(model=model, monthly_usd=price, currency=currency, cpu='2 vCPU',
                memory='4 GB', storage='40 GB SSD', price_note=note,
                source_url='https://example.com/pricing', checked_at='2026-11-01T12:00:00Z')

def provider(name, rows):
    return dict(name=name, source_url='https://example.com/pricing', list_prices=rows)

class HomeCatalogTests(unittest.TestCase):
    def test_uses_only_validated_pricing_and_groups_original_currencies(self):
        data = dict(generated_at='2026-11-01T12:00:00Z', providers=[
            provider('Alpha', [plan('Large', '10'), plan('Small', '2', note='IPv6 only'),
                               plan('Medium', '4')]),
            provider('Beta', [plan('One', '1', 'EUR'), plan('Two', '2', 'EUR'), plan('Three', '3', 'EUR')]),
            provider('Hidden', [plan('Unsupported', '0.01')]),
        ])
        result = catalog(data, {'Alpha':'card', 'Beta':'card', 'Hidden':'card'}, [])
        self.assertEqual(result['plan_count'], 6)
        self.assertEqual(result['provider_count'], 2)
        self.assertEqual(result['snapshot'], '2026-11-01')
        html = result['plan_rows']
        self.assertLess(html.index('data-price="2"'), html.index('data-price="10"'))
        self.assertLess(html.index('data-currency="USD"'), html.index('data-currency="EUR"'))
        self.assertIn('IPv6 only', html)
        self.assertNotIn('Unsupported', html)
        self.assertIn('/alpha-pricing/', result['provider_tiles'])
        self.assertIn('No verified discounts currently.', result['featured'])
        self.assertNotIn('Save ', html)

    def test_offer_feature_preserves_actual_intro_terms(self):
        x = dict(id='alpha-one', provider='Alpha', plan='One', promo_monthly_usd='2',
                 regular_monthly_usd='6', discount_percent=67, promo_months=3,
                 renewal_monthly_usd='6', upfront_usd='', vcpus='1 vCPU', memory='2 GB',
                 disk='20 GB', contract_note='12-month term', verified_at='2026-11-01')
        html = featured_deals([x])
        for s in ['Save 67%', '$2', '3 months', '12-month term', 'Renewal: $6/mo',
                  'Check upfront total', '/deals/alpha-one/', '2026-11-01']:
            self.assertIn(s, html)

if __name__ == '__main__':
    unittest.main()
