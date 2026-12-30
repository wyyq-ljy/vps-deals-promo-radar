import hashlib
import unittest
from html.parser import HTMLParser
from xml.etree import ElementTree
import build

GUIDE = '/vps-hosting-with-ddos-protection/'
CANONICAL = 'https://vps.madebyyong.com' + GUIDE


class GuideHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.canonicals = []
        self.links = set()
        self.images_missing_alts = []
        self.title = False
        self.description = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.title = True
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href'))
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content')
        if tag == 'a':
            self.links.add(a.get('href'))
        if tag == 'img' and 'alt' not in a:
            self.images_missing_alts.append(a.get('src'))


class TestVPSHostingGuide(unittest.TestCase):
    def test_guide_is_indexable_and_separate_from_the_comparison(self):
        build.build()
        page = build.OUT / GUIDE.strip('/') / 'index.html'
        markup = page.read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [CANONICAL])
        self.assertTrue(parser.title and parser.description)
        self.assertEqual(parser.images_missing_alts, [])
        self.assertIn('/ddos-protected-vps/', parser.links)
        self.assertIn('https://wiki.buyvm.net/doku.php/ddos', parser.links)
        self.assertIn('https://portal.datapacket.net/store/vps-hosting', parser.links)
        self.assertNotIn('aff.php', markup)
        self.assertLess(markup.index('class="guide-answer"'), markup.index('class="affiliate-disclosure"'))
        self.assertLess(markup.index('class="affiliate-disclosure"'), markup.index('href="/ddos-protected-vps/"'))
        self.assertNotIn('<!-- affiliate disclosure -->', markup)
        legacy_css = (build.OUT / 'vps-hosting-guide.css').read_bytes()
        version = hashlib.sha256(legacy_css).hexdigest()[:12]
        asset = f'vps-hosting-guide.{version}.css'
        self.assertEqual((build.OUT / asset).read_bytes(), legacy_css)
        self.assertIn(f'href="/{asset}"', markup)
        self.assertNotIn('href="/vps-hosting-guide.css"', markup)
        topic = (build.OUT / 'ddos-protected-vps' / 'index.html').read_text('utf-8')
        self.assertIn(f'href="{GUIDE}"', topic)
        self.assertIn('<h1 id="title">DDoS Protected VPS</h1>', topic)
        sitemap = ElementTree.parse(build.OUT / 'sitemap.xml')
        locs = [node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(CANONICAL), 1)
        self.assertEqual(locs.count('https://vps.madebyyong.com/ddos-protected-vps/'), 1)


    def test_outage_guide_has_distinct_canonical_and_links(self):
        build.build()
        route = '/vps-server-ddos-protection/'
        canonical = 'https://vps.madebyyong.com' + route
        markup = (build.OUT / route.strip('/') / 'index.html').read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [canonical])
        self.assertTrue(parser.title and parser.description)
        self.assertIn(GUIDE, parser.links)
        self.assertIn('https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-522/', parser.links)
        self.assertIn('Example, not a benchmark:', markup)
        self.assertNotIn('aff.php', markup)
        for source in (GUIDE, '/ddos-protected-vps/'):
            self.assertIn(f'href="{route}"', (build.OUT / source.strip('/') / 'index.html').read_text('utf-8'))
        sitemap = ElementTree.parse(build.OUT / 'sitemap.xml')
        locs = [node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(canonical), 1)

    def test_origin_guide_has_distinct_canonical_and_links(self):
        build.build()
        route = '/protect-vps-from-ddos/'
        canonical = 'https://vps.madebyyong.com' + route
        markup = (build.OUT / route.strip('/') / 'index.html').read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [canonical])
        self.assertTrue(parser.title and parser.description)
        self.assertEqual(parser.images_missing_alts, [])
        for link in (GUIDE, '/vps-server-ddos-protection/', '/ddos-protected-vps/'):
            self.assertIn(link, parser.links)
        self.assertIn('https://developers.cloudflare.com/ssl/origin-configuration/authenticated-origin-pull/', parser.links)
        self.assertNotIn('aff.php', markup)
        self.assertIn(f'href="{route}"', (build.OUT / 'ddos-protected-vps/' / 'index.html').read_text('utf-8'))
        locs = [node.text for node in ElementTree.parse(build.OUT / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(canonical), 1)


    def test_policy_guide_has_distinct_canonical_and_links(self):
        build.build()
        route = '/ddos-vps-hosting/'
        canonical = 'https://vps.madebyyong.com' + route
        markup = (build.OUT / route.strip('/') / 'index.html').read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [canonical])
        self.assertTrue(parser.title and parser.description)
        self.assertEqual(parser.images_missing_alts, [])
        for link in (GUIDE, '/vps-server-ddos-protection/', '/ddos-protected-vps/'):
            self.assertIn(link, parser.links)
        for source in ('https://www.liquidweb.com/vps-hosting/ddos-protected/',
                       'https://www.hostinger.com/support/what-are-anti-ddos-events-in-hostinger-vps/',
                       'https://vpsdime.com/knowledgebase/acceptable-use/ddos-policy'):
            self.assertIn(source, parser.links)
        self.assertNotIn('aff.php', markup)
        self.assertLess(markup.index('class="guide-answer"'), markup.index('class="affiliate-disclosure"'))
        self.assertIn(f'href="{route}"', (build.OUT / 'ddos-protected-vps/' / 'index.html').read_text('utf-8'))
        locs = [node.text for node in ElementTree.parse(build.OUT / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(canonical), 1)

    def test_migration_guide_has_distinct_canonical_and_links(self):
        build.build()
        route = '/ddos-vps-servers/'
        canonical = 'https://vps.madebyyong.com' + route
        markup = (build.OUT / route.strip('/') / 'index.html').read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [canonical])
        self.assertTrue(parser.title and parser.description)
        self.assertEqual(parser.images_missing_alts, [])
        for link in (GUIDE, '/ddos-vps-hosting/', '/ddos-protected-vps/',
                     'https://docs.ovhcloud.com/en/guides/bare-metal-cloud/virtual-private-servers/vps-faq',
                     'https://docs.vultr.com/products/compute/instances/cloud-compute/features/ddos-protection',
                     'https://docs.digitalocean.com/platform/ddos-protection/'):
            self.assertIn(link, parser.links)
        self.assertNotIn('aff.php', markup)
        self.assertLess(markup.index('class="guide-answer"'), markup.index('class="affiliate-disclosure"'))
        self.assertIn(f'href="{route}"', (build.OUT / 'ddos-protected-vps/' / 'index.html').read_text('utf-8'))
        locs = [node.text for node in ElementTree.parse(build.OUT / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(canonical), 1)


    def test_buyvm_guide_has_distinct_canonical_and_sources(self):
        build.build()
        route = '/buyvm-ddos-protection/'
        canonical = 'https://vps.madebyyong.com' + route
        markup = (build.OUT / route.strip('/') / 'index.html').read_text('utf-8')
        parser = GuideHTML()
        parser.feed(markup)
        self.assertEqual(parser.h1, 1)
        self.assertEqual(parser.canonicals, [canonical])
        self.assertTrue(parser.title and parser.description)
        self.assertEqual(parser.images_missing_alts, [])
        for link in ('/ddos-protected-vps/', '/vps-hosting-with-ddos-protection/',
                     'https://buyvm.net/ddos-protection/',
                     'https://wiki.buyvm.net/doku.php/ddos'):
            self.assertIn(link, parser.links)
        self.assertNotIn('aff.php', markup)
        self.assertLess(markup.index('class="guide-answer"'), markup.index('class="affiliate-disclosure"'))
        self.assertIn(f'href="{route}"', (build.OUT / 'ddos-protected-vps/' / 'index.html').read_text('utf-8'))
        locs = [node.text for node in ElementTree.parse(build.OUT / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(canonical), 1)
