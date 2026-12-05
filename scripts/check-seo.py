"""Validate search metadata, entity references, crawl files, and CSP integrity."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
from html import unescape
from build import SHORT_SERIES, STRUCTURED_DATA, signup_section
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://www.theadammattisshow.com/'
html = (ROOT / 'dist/index.html').read_text()
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.canonicals = []
        self.h1s = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, 'Duplicate HTML id'
            self.ids.add(a['id'])
        if tag == 'h1': self.h1s += 1
        if tag == 'link' and a.get('rel') == 'canonical': self.canonicals.append(a['href'])
        assert not any(k.startswith('on') for k in a), 'Inline executable event'
        if tag == 'script' and a.get('type') != 'application/ld+json':
            assert a.get('src'), 'Unexpected inline executable script'

page = Page()
page.feed(html)
assert page.h1s == 1
assert page.canonicals == [BASE]
raw = STRUCTURED_DATA.search(html)[2]
graph = json.loads(raw)['@graph']
ids = {node['@id'] for node in graph}
assert len(ids) == len(graph)
def check_refs(value):
    if isinstance(value, dict):
        if list(value) == ['@id']: assert value['@id'] in ids, value
        for child in value.values(): check_refs(child)
    elif isinstance(value, list):
        for child in value: check_refs(child)
check_refs(graph)
for node in graph:
    if node['@type'] == 'PodcastEpisode':
        assert node['url'].split('#')[1] in page.ids
    if node['@type'] == 'FAQPage':
        for question in node['mainEntity']:
            assert question['name'] in html
            assert question['acceptedAnswer']['text'] in html
visible_source = unescape(STRUCTURED_DATA.sub("", html))
assert "—" not in visible_source
assert not re.search(r"\b(weekly|twice a week|once a week|SAFe)\b", visible_source)
assert SHORT_SERIES in visible_source
signup, form_source = signup_section()
assert ('id="signup"' in html) == bool(signup)
assert f"form-action {form_source};" in html
urls = ET.parse(ROOT / 'dist/sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
assert [u.text for u in urls] == [BASE, BASE + "privacy.html"]
assert 'Sitemap: ' + BASE + 'sitemap.xml' in (ROOT / 'dist/robots.txt').read_text()
for name in ('privacy.html', '_headers', 'robots.txt', 'sitemap.xml'):
    assert (ROOT / name).read_bytes() == (ROOT / 'dist' / name).read_bytes()
print('PASS: canonical, entity graph, visible FAQ parity, episode anchors, signup, sitemap, robots, build parity')

headers = json.loads((ROOT / 'vercel.json').read_text())['headers'][0]['headers']
live = {h['key']: h['value'] for h in headers}
assert f"form-action {form_source};" in live['Content-Security-Policy']
assert "'unsafe-inline'" not in live['Content-Security-Policy']
assert "frame-ancestors 'none'" in live['Content-Security-Policy']
assert live['X-Frame-Options'] == 'DENY'
assert live['X-Content-Type-Options'] == 'nosniff'
assert live['Referrer-Policy'] == 'strict-origin-when-cross-origin'
for name, value in live.items():
    assert name + ': ' + value in (ROOT / 'dist/_headers').read_text()
privacy = (ROOT / 'dist/privacy.html').read_text()
assert 'href="#main"' in privacy
assert 'href="/privacy.html"' in html
assert 'G-LPMFJTRBE5' in privacy
assert 'https://open.spotify.com' in live['Permissions-Policy']
print('PASS: Vercel/header parity, anti-framing, privacy navigation and Spotify permissions')
