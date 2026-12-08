"""Audit the generated public site; no network, AI or paid API calls."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.noindex = False
        self.h1 = 0
        self.title = False
        self.description = False
        self.schemas = []
        self._schema = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and 'canonical' in (a.get('rel') or '').split():
            self.canonicals.append(a.get('href'))
        if tag == 'meta':
            if (a.get('name') or '').lower() in ('robots', 'googlebot'):
                self.noindex |= 'noindex' in (a.get('content') or '').lower()
            if a.get('name') == 'description':
                self.description = bool((a.get('content') or '').strip())
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.title = True
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._schema = []

    def handle_data(self, data):
        if self._schema is not None:
            self._schema.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self._schema is not None:
            self.schemas.append(''.join(self._schema))
            self._schema = None

def audit(root, origin):
    root = Path(root)
    origin = origin.rstrip('/')
    expected = urlsplit(origin)
    failures, pages = [], []
    robots = (root / 'robots.txt').read_text(encoding='utf-8')
    if f'Sitemap: {origin}/sitemap.xml' not in robots.splitlines():
        failures.append('robots.txt: canonical sitemap declaration missing')
    # This generated public directory intentionally allows all crawling.
    # Deployment/WAF and actual indexing must be checked separately.
    if any(line.strip().lower() == 'disallow: /' for line in robots.splitlines()):
        failures.append('robots.txt: blanket disallow')
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls = [node.text or '' for node in ET.parse(root / 'sitemap.xml').findall('s:url/s:loc', ns)]
    if not urls or origin + '/' not in urls:
        failures.append('sitemap.xml: no canonical homepage')
    if len(urls) != len(set(urls)):
        failures.append('sitemap.xml: duplicate URLs')
    for url in urls:
        p = urlsplit(url)
        if (p.scheme, p.netloc) != (expected.scheme, expected.netloc) or p.query or p.fragment or not p.path.endswith('/') or '..' in p.path.split('/'):
            failures.append(f'{url}: unexpected sitemap URL')
            continue
        file = root / p.path.lstrip('/') / 'index.html'
        if not file.is_file():
            failures.append(f'{url}: generated page missing')
            continue
        page = Page()
        page.feed(file.read_text(encoding='utf-8'))
        errors = []
        if page.canonicals != [url]: errors.append('canonical mismatch')
        if page.noindex: errors.append('noindex in sitemap')
        if page.h1 != 1: errors.append('expected one H1')
        if not page.title or not page.description: errors.append('missing title/description')
        for schema in page.schemas:
            try: json.loads(schema)
            except ValueError: errors.append('invalid JSON-LD')
        pages.append({'url': url, 'errors': errors})
        failures.extend(f'{url}: {error}' for error in errors)
    return {'scope': 'generated static files only', 'origin': origin, 'pages': pages,
            'errors': failures, 'passed': not failures,
            'live_crawl': 'not_checked', 'gsc': 'not_checked', 'ai_visibility': 'not_checked'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='site')
    parser.add_argument('--origin', default='https://vps.madebyyong.com')
    args = parser.parse_args()
    report = audit(args.root, args.origin)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['passed'] else 1)
