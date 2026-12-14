import csv
import unittest
import build

class TestDdosComparison(unittest.TestCase):
    def test_isolated_comparison(self):
        build.build()
        path = build.OUT / 'ddos-protected-vps'
        html = (path / 'index.html').read_text('utf-8')
        self.assertIn('href="https://vps.madebyyong.com/ddos-protected-vps/"', html)
        self.assertIn('href="style.css"', html)
        self.assertIn('src="app.js"', html)
        self.assertIn('href="/ddos-protected-vps/"', (build.OUT/'index.html').read_text('utf-8'))
        self.assertIn('https://vps.madebyyong.com/ddos-protected-vps/', (build.OUT/'sitemap.xml').read_text('utf-8'))
        for name in ('style.css', 'app.js', 'ddos-protected-vps.csv'):
            self.assertEqual((path/name).read_bytes(), (build.ROOT/'templates'/'ddos-protected-vps'/name).read_bytes())
        with (path/'ddos-protected-vps.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 9)
        self.assertTrue(all(len(row) == 7 for row in rows))
        self.assertEqual(rows[5][0], 'DataPacket.net')
        self.assertIn('USD 6.99/mo', rows[5][1])
