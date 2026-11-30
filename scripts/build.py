"""Build the static academic website. No network access is required."""
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
TEMPLATE = (ROOT / 'templates/base.html').read_text(encoding='utf-8')
PUBLICATIONS = json.loads((CONTENT / 'publications.json').read_text(encoding='utf-8'))
NAV = [('research', 'Research'), ('publications', 'Publications'), ('software', 'Software'), ('teaching', 'Teaching'), ('curriculum', 'CV')]
SITE_URL = 'https://annalivia.github.io/academic-website/'

AWARDS = '''<ul class="awards-list">
<li><time>2025</time><div><strong>Young Women 4 OR 2024–25</strong><span>EURO WISDOM Forum · February 2025</span></div></li>
<li><time>2022</time><div><strong>Honorable Mention — RAS Student Paper Competition</strong><span>INFORMS Railway Applications Section · October 2022</span></div></li>
<li><time>2022</time><div><strong>Finalist — AIROYoung Best Thesis</strong><span>One of four finalists · Optimization and Decision Science (ODS 2022)</span></div></li>
<li><time>2018</time><div><strong>Outstanding graduate recognition</strong><span>One of 400 outstanding students recognized by Sapienza University of Rome</span></div></li>
</ul>'''

RESEARCH_CARDS = '''<div class="research-grid">
<article class="research-item"><span class="research-number">01</span><h3>Railway operations<br>&amp; scheduling</h3><p>Train dispatching, routing selection and rescheduling. Optimization approaches for disruption management and safe place assignment.</p></article>
<article class="research-item"><span class="research-number">02</span><h3>Clustering<br>&amp; optimization</h3><p>Large-scale minimum sum-of-squares clustering, strong bounds and anticlustering-based validation. Research interests include fair clustering.</p></article>
<article class="research-item"><span class="research-number">03</span><h3>Resource allocation<br>&amp; sustainability</h3><p>Waste management and job shop scheduling, alongside teaching resources on optimizing food donation delivery.</p></article>
</div>'''

COURSES = [
    ('analisi-matematica-i-2526', '2025–26', 'Analisi Matematica I', 'First semester · Ingegneria Gestionale'),
    ('osr', '2024–25', 'Ottimizzazione su Reti', 'First semester · Ingegneria Gestionale'),
    ('ipco-23-24', '2023–24', 'Programmazione Intera e Ottimizzazione Combinatoria', 'Second semester'),
    ('lab-ro-22-23', '2022–23', 'Laboratorio di Ricerca Operativa', 'Second semester'),
    ('lab-ro-21-22', '2021–22', 'Laboratorio di Ricerca Operativa', 'Second semester'),
]

DETAILS = {
    'announcements': ('Announcements archive', 'Teaching', 'Previous course announcements and examination notices.'),
    'publications/avoc': ('AVOC', 'Software · Clustering', 'Anticlustering Validation Of Clustering.'),
    'publications/tsrsp': ('Train Single-Routing Selection Problem', 'Software · Railway optimization', 'Research article and benchmark instances for the TSRSP.'),
    'publications/sos': ('SoS — Solution Simulator', 'Software · Teaching case', 'An offline application for the teaching case “Optimizing Food Donation Delivery for Nonprofit Company”.'),
    'teaching/analisi-matematica-i-2627': ('Analisi Matematica I', 'Teaching · 2026–2027', 'Sapienza University of Rome · Ingegneria Gestionale · Canale A–K'),
}
for slug, year, title, description in COURSES:
    DETAILS['teaching/' + slug] = (title, 'Teaching · ' + year, 'Sapienza University of Rome · ' + description)
    if slug.startswith('lab-ro'):
        for child, child_title in [('corso', 'Corso'), ('materiale', 'Materiale'), ('competizione', 'Competizione')]:
            DETAILS[f'teaching/{slug}/{child}'] = (child_title, 'Laboratorio di Ricerca Operativa · ' + year, 'Sapienza University of Rome · Course resources')


def publication_list(root, selected=True):
    items = []
    for publication in sorted(PUBLICATIONS, key=lambda p: -p['year']):
        p = publication
        if selected and not p.get('selected', True):
            continue
        doi = 'https://doi.org/' + p['doi']
        authors = escape(p['authors']).replace('A. L. Croella', '<strong>A. L. Croella</strong>')
        links = [f'<a href="{doi}">Published version ↗</a>']
        for link in p.get('links', []):
            url = link['url'] if link['url'].startswith('https://') else root + link['url']
            links.append(f'<a href="{escape(url, quote=True)}">{escape(link["label"])} ↗</a>')
        award = f'<p class="award-note">{escape(p["award"])}</p>' if p.get('award') else ''
        items.append(f'''<article class="publication" data-publication><time class="publication-year">{p['year']}</time><div><h3><a href="{doi}">{escape(p['title'])}</a></h3><p>{authors}</p><p class="publication-venue"><em>{escape(p['venue'])}</em>, {p['year']}</p>{award}<div class="publication-links">{''.join(links)}</div></div></article>''')
    return '\n'.join(items)


def substitute(text, values):
    for key, value in values.items():
        text = text.replace('{{' + key + '}}', str(value))
    return text


def navigation(section, root):
    links = []
    for slug, label in NAV:
        active = ' aria-current="page"' if section == slug or (section == 'software' and slug == 'software') else ''
        links.append(f'<a href="{root}{slug}/"{active}>{label}</a>')
    links.append(f'<a href="{root}#contact">Contact</a>')
    return ''.join(links)


def build_page(route, title, body, section='', lang='en', description=''):
    root = '../' * len(route.split('/')) if route else './'
    target = ROOT / route / 'index.html'
    values = {
        'root': root, 'selected_publications': publication_list(root), 'awards': AWARDS,
        'all_publications': publication_list(root, selected=False), 'publication_count': len(PUBLICATIONS),
        'research_cards': RESEARCH_CARDS, 'year': datetime.now(timezone.utc).year,
        'navigation': navigation(section, root), 'title': escape(title),
        'canonical': SITE_URL + (route + '/' if route else ''),
        'lang': lang, 'page_class': 'home-page' if not route else 'inner-page',
        'description': escape(description or 'Anna Livia Croella — Operations Research, Universitas Mercatorum and Sapienza University of Rome.', quote=True),
    }
    if route == 'teaching':
        entries = []
        for slug, year, name, detail in COURSES:
            entries.append(f'<li><a href="{root}teaching/{slug}/"><span class="course-year">{year}</span><div><h3>{escape(name)}</h3><p>{escape(detail)} · Sapienza</p></div><span aria-hidden="true">↗</span></a></li>')
        values['past_courses'] = '<ul class="course-list">' + ''.join(entries) + '</ul>'
    values['content'] = substitute(body, values)
    document = substitute(TEMPLATE, values)
    if re.search(r'\{\{\w+\}\}', document):
        raise ValueError('Unresolved template slot in ' + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(document, encoding='utf-8')
    return target


pages = []
for route, title, section, filename in [
    ('', 'Operations Research', '', 'home'), ('research', 'Research', 'research', 'research'),
    ('publications', 'Publications', 'publications', 'publications'),
    ('software', 'Software & resources', 'software', 'software'),
    ('teaching', 'Teaching', 'teaching', 'teaching'),
    ('curriculum', 'Curriculum vitae', 'curriculum', 'curriculum'),
]:
    pages.append(build_page(route, title, (CONTENT / (filename + '.html')).read_text(encoding='utf-8'), section))

for file in sorted((CONTENT / 'pages').glob('*.html')):
    route = file.stem.replace('__', '/')
    title, label, intro = DETAILS[route]
    root = '../' * len(route.split('/'))
    section = 'teaching' if route.startswith('teaching/') or route == 'announcements' else 'software'
    parent = 'teaching' if section == 'teaching' else 'software'
    breadcrumb = f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span aria-hidden="true">/</span><a href="{root}{parent}/">{parent.title()}</a></nav>'
    content = file.read_text(encoding='utf-8')
    notice = ''
    if route.startswith('teaching/') and '2627' not in route:
        notice = '<p class="archive-notice">Archived course page. Information and materials refer to the academic year shown above. <a href="' + root + 'teaching/">View current teaching →</a></p>'
    if route == 'announcements':
        notice = '<p class="archive-notice">Archived announcements from the previous site. For current information, consult the relevant <a href="' + root + 'teaching/">course page</a>.</p>'
    course_nav = ''
    if 'lab-ro-' in route:
        parent_route = '/'.join(route.split('/')[:2])
        links = []
        for suffix, name in [('', 'Overview'), ('/corso', 'Corso'), ('/materiale', 'Materiale'), ('/competizione', 'Competizione')]:
            active = ' aria-current="page"' if route == parent_route + suffix else ''
            links.append(f'<a href="{root}{parent_route}{suffix}/"{active}>{name}</a>')
        course_nav = '<nav class="course-navigation" aria-label="Course pages">' + ''.join(links) + '</nav>'
    body = f'<div class="page-heading">{breadcrumb}<p class="eyebrow">{escape(label)}</p><h1>{escape(title)}</h1><p class="page-intro">{escape(intro)}</p></div><div class="page-body">{notice}{course_nav}<div class="prose">{content}</div></div>'
    pages.append(build_page(route, title, body, section, 'it' if section == 'teaching' else 'en'))

error_page = substitute(TEMPLATE, {
    'root': '/academic-website/', 'lang': 'en', 'title': 'Page not found',
    'description': 'The requested page could not be found.',
    'canonical': SITE_URL + '404.html', 'page_class': 'inner-page',
    'year': datetime.now(timezone.utc).year,
    'navigation': navigation('', '/academic-website/'),
    'content': '<div class="page-heading"><p class="eyebrow">404</p><h1>Page not found.</h1><p class="page-intro">The page may have moved. Browse research, publications or teaching from the navigation above.</p></div><div class="page-body"><a class="button button-primary" href="/academic-website/">Back to the homepage</a></div>',
})
(ROOT / '404.html').write_text(error_page, encoding='utf-8')
urls = [SITE_URL + (str(p.parent.relative_to(ROOT)).replace('\\', '/') + '/' if p.parent != ROOT else '') for p in pages]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join('<url><loc>' + escape(url) + '</loc></url>' for url in urls) + '\n</urlset>\n'
(ROOT / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
print(f'Built {len(pages)} pages, a custom 404 and the sitemap.')
