"""Check affiliate readiness on real current data, separately from parser fixtures."""
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import build

class AffiliateReadinessTests(unittest.TestCase):
    def test_public_legal_pages_and_disclosure(self):
        with tempfile.TemporaryDirectory() as d, patch.object(build, "OUT", Path(d)):
            build.build()
            base = Path(d)
            paths = ("privacy", "terms", "disclaimer", "contact", "about")
            for name in paths:
                page = (base/name/"index.html").read_text("utf8")
                self.assertIn("contact@madebyyong.com", page)
                self.assertIn('href="https://vps.madebyyong.com/'+name+'/"', page)
                for dest in paths:
                    self.assertIn('href="/'+dest+'"', page)
            home = (base/"index.html").read_text("utf8")
            compare = (base/"compare/index.html").read_text("utf8")
            self.assertIn('class="affiliate-disclosure"',home)
            self.assertLess(home.index('class="affiliate-disclosure"'),home.index('id="plans"'))
            self.assertIn('href="/about"',home)
            self.assertIn("Data snapshot:",home)
            count = re.search(r'<strong>(\d+)</strong><span>Providers</span>',home).group(1)
            self.assertIn("Providers ("+count+")",compare)
            for page in base.glob("*-pricing/index.html"):
                html = page.read_text("utf8")
                self.assertIn('class="affiliate-disclosure"',html)
                self.assertIn("Source checked",html)
                self.assertIn("Billing / renewal",html)
            for page in base.glob("providers/*/index.html"):
                self.assertIn('class="affiliate-disclosure"',page.read_text("utf8"))

if __name__ == '__main__':
    unittest.main()
