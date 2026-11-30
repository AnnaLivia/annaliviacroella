"""Export the owner's public Google Site as a standalone GitHub Pages site."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs, unquote
import hashlib
import html
import json
import os
import re

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://annaliviacroella.site.uniroma1.it'
CACHE = ROOT / '.cache'
ASSETS = ROOT / 'assets'
CACHE.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)


def download(url):
    response = requests.get(url, timeout=90)
    response.raise_for_status()
    return response


def page(path):
    target = CACHE / (path.strip('/').replace('/', '__') + '.html')
    if not target.exists():
        target.write_bytes(download(ORIGIN + path).content)
    return path, BeautifulSoup(target.read_text(encoding='utf-8'), 'html.parser')


home_path, home = page('/home')
paths = list(dict.fromkeys(a['href'] for a in home.select('a[href]') if a['href'].startswith('/') and not a['href'].startswith('//')))
pages = dict(ThreadPoolExecutor(max_workers=6).map(page, paths))
print('Downloaded pages:', len(pages), flush=True)


def output_path(path):
    return ROOT / ('index.html' if path == '/home' else path.strip('/') + '/index.html')


def relative(target, current):
    return os.path.relpath(target, output_path(current).parent).replace('\\', '/')


base_css_url = next(x['href'] for x in home.select('link[rel=stylesheet]') if 'gstatic.com' in x['href'])
base_css = ASSETS / 'google-sites-layout.css'
if not base_css.exists():
    base_css.write_bytes(download(base_css_url).content)

# Download all content images and background images, so Google Sites is not
# required to serve them after the original site is retired.
asset_urls = set()
for soup in pages.values():
    for section in soup.select('section'):
        for image in section.select('img[src]'):
            asset_urls.add(image['src'])
        for element in section.select('[style]'):
            asset_urls.update(re.findall(r'url\([\'\"]?(https?[^)\'\"]+)', element['style']))
mapping_file = CACHE / 'assets.json'
mapping = json.loads(mapping_file.read_text()) if mapping_file.exists() else {}


def asset(url):
    if url in mapping and (ROOT / mapping[url]).exists():
        return url, mapping[url]
    response = download(url)
    mime = response.headers.get('Content-Type', '').split(';')[0]
    ext = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp', 'image/svg+xml': '.svg', 'image/gif': '.gif'}.get(mime, '.img')
    name = 'assets/' + hashlib.sha256(url.encode()).hexdigest()[:18] + ext
    (ROOT / name).write_bytes(response.content)
    return url, name


for url, local in ThreadPoolExecutor(max_workers=8).map(asset, sorted(asset_urls)):
    mapping[url] = local
mapping_file.write_text(json.dumps(mapping, indent=2))
print('Downloaded images:', len(mapping), flush=True)

labels = {}
for path in paths:
    anchor = home.find('a', href=path)
    labels[path] = anchor.get_text(' ', strip=True) or path.rsplit('/', 1)[-1]
labels['/home'] = 'Home'


def link(path, current):
    active = ' aria-current="page"' if path == current else ''
    return f'<a href="{relative(output_path(path), current)}"{active}>{html.escape(labels[path])}</a>'


def navigation(current):
    parts = [link('/home', current)]
    for path in ['/publications', '/curriculum', '/teaching', '/announcements']:
        children = [p for p in paths if p.startswith(path + '/')]
        if children:
            items = ''.join('<li>' + link(p, current) + '</li>' for p in children)
            parts.append(f'<div class="nav-group">{link(path, current)}<details><summary aria-label="Show {html.escape(labels[path])} pages">▾</summary><ul>{items}</ul></details></div>')
        else:
            parts.append(link(path, current))
    return '<header class="site-header"><a class="site-name" href="' + relative(ROOT / 'index.html', current) + '">Anna Livia Croella</a><nav aria-label="Main navigation">' + ''.join(parts) + '</nav></header>'


for path, soup in pages.items():
    sections = soup.select('section')
    for section in sections:
        for element in section.select('script, .PPhIP'):
            element.decompose()
        for element in [section, *section.find_all(True)]:
            for name in list(element.attrs):
                if name.startswith(('js', 'data-', 'on')):
                    del element[name]
            if element.name == 'img':
                element['src'] = relative(ROOT / mapping[element['src']], path)
                element['loading'] = 'lazy'
                if not element.get('alt'):
                    element['alt'] = element.get('aria-label', '')
            if element.get('style'):
                for url, local in mapping.items():
                    if url in element['style']:
                        element['style'] = element['style'].replace(url, relative(ROOT / local, path))
            if element.name == 'iframe':
                element['loading'] = 'lazy'
                element['title'] = element.get('aria-label', 'Embedded document')
            if element.name == 'a' and element.get('href'):
                href = element['href']
                parsed = urlparse(href)
                if parsed.netloc in ['www.google.com', 'google.com'] and parsed.path == '/url':
                    href = parse_qs(parsed.query).get('q', [href])[0]
                    parsed = urlparse(href)
                if parsed.netloc == urlparse(ORIGIN).netloc or (href.startswith('/') and not href.startswith('//')):
                    internal = unquote(parsed.path).rstrip('/') or '/home'
                    if internal in pages:
                        href = relative(output_path(internal), path)
                        if parsed.fragment:
                            href += '#' + parsed.fragment
                element['href'] = href
                if element.get('target') == '_blank':
                    element['rel'] = 'noopener noreferrer'
    title = soup.title.get_text(strip=True)
    styles = '\n'.join(s.get_text() for s in soup.find_all('style'))
    # Inline theme rules remain next to each page, for faithful typography/layout.
    theme_parent = soup.select_one('.UtePc').parent
    theme_classes = ' '.join(theme_parent.get('class', []))
    content = '\n'.join(str(s) for s in sections)
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="Anna Livia Croella — academic website, research, publications and teaching.">
<link rel="stylesheet" href="{relative(base_css, path)}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Quicksand:wght@300;400;700&family=Source+Sans+Pro:ital,wght@0,400;0,600;0,700;1,400&display=swap">
<style>{styles}</style><link rel="stylesheet" href="{relative(ASSETS / 'site.css', path)}"></head>
<body><a class="skip-link" href="#main-content">Skip to content</a>{navigation(path)}
<div class="{theme_classes}"><main id="main-content" class="UtePc RCETm" tabindex="-1">{content}</main></div>
</body></html>'''
    target = output_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(document, encoding='utf-8')

(ROOT / '.nojekyll').touch()
(ROOT / '404.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title><body style="font:18px system-ui;max-width:640px;margin:15vh auto;padding:24px"><h1>Page not found</h1><p>This page may have moved.</p><a href="./">Visit the homepage</a></body></html>''', encoding='utf-8')
print('Export complete.', flush=True)
