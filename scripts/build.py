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
TEACHING = json.loads((CONTENT / 'teaching.json').read_text(encoding='utf-8'))
HOME_PUBLICATION_IDS = ('train-routing-2026', 'clustering-bounds-2026', 'train-rescheduling-2024')
NAV = [('research', 'Research'), ('publications', 'Publications'), ('software', 'Software'), ('teaching', 'Teaching'), ('curriculum', 'CV')]
SITE_URL = 'https://annalivia.github.io/annaliviacroella/'

AWARDS = json.loads((CONTENT / 'awards.json').read_text(encoding='utf-8'))
HOME_AWARD_IDS = ('young-women-4-or', 'ras-student-paper-2022', 'outstanding-graduate-2018')


def award_list(root, featured=False):
    by_id = {a['id']: a for a in AWARDS}
    awards = [by_id[award_id] for award_id in HOME_AWARD_IDS] if featured else AWARDS
    rows = []
    for award in awards:
        date = ' datetime="' + escape(award['date'], quote=True) + '"' if award.get('date') else ''
        year = '<time' + date + '>' + escape(award['year']) + '</time>'
        title = escape(award['title'])
        if featured:
            title = '<br>'.join(escape(part) for part in re.split(r'\s+[—–-]\s+', award['title']))
            link = root + 'curriculum/#' + award['id']
            rows.append('<li>' + year + '<a href="' + escape(link, quote=True) + '">' + title + '</a></li>')
        else:
            rows.append('<li id="' + escape(award['id'], quote=True) + '">' + year + '<div><strong>' + title + '</strong><span>' + escape(award['details']) + '</span></div></li>')
    css_class = 'awards-preview' if featured else 'awards-list'
    return '<ul class="' + css_class + '">' + ''.join(rows) + '</ul>'


RESEARCH_CARDS = '''<div class="research-grid">
<article class="research-item"><span class="research-number">01</span><h3>Railway operations<br>&amp; scheduling</h3><p>Train dispatching, routing selection and rescheduling. Optimization approaches for disruption management and safe place assignment.</p><a class="text-link" href="{{root}}publications/#train-routing-2026">Related publications →</a></article>
<article class="research-item"><span class="research-number">02</span><h3>Clustering<br>&amp; optimization</h3><p>Large-scale minimum sum-of-squares clustering, strong bounds and anticlustering-based validation.</p><a class="text-link" href="{{root}}publications/#clustering-bounds-2026">Related publication →</a></article>
<article class="research-item"><span class="research-number">03</span><h3>Resource allocation<br>&amp; sustainability</h3><p>Waste management and job shop scheduling, alongside teaching resources on optimizing food donation delivery.</p><a class="text-link" href="{{root}}software/#sos">Explore the teaching tool →</a></article>
</div>'''

COURSES = [
    ('analisi-matematica-i-2526', '2025–26', 'Analisi Matematica I', 'First semester · Ingegneria Gestionale'),
    ('osr', '2024–25', 'Ottimizzazione su Reti', 'First semester · Ingegneria Gestionale'),
    ('ipco-23-24', '2023–24', 'Programmazione Intera e Ottimizzazione Combinatoria', 'Second semester'),
    ('lab-ro-22-23', '2022–23', 'Laboratorio di Ricerca Operativa', 'Second semester'),
    ('lab-ro-21-22', '2021–22', 'Laboratorio di Ricerca Operativa', 'Second semester'),
]

DETAILS = {
    'teaching/analisi-matematica-i-2627': ('Analisi Matematica I', 'Teaching · 2026–2027', 'Sapienza University of Rome · Ingegneria Gestionale · Canale A–K'),
}
for slug, year, title, description in COURSES:
    DETAILS['teaching/' + slug] = (title, 'Teaching · ' + year, 'Sapienza University of Rome · ' + description)
    if slug.startswith('lab-ro'):
        for child, child_title in [('corso', 'Corso'), ('materiale', 'Materiale'), ('competizione', 'Competizione')]:
            DETAILS[f'teaching/{slug}/{child}'] = (child_title, 'Laboratorio di Ricerca Operativa · ' + year, 'Sapienza University of Rome · Course resources')


def publication_list(root, publication_ids=None):
    items = []
    if publication_ids is None:
        publications = sorted(PUBLICATIONS, key=lambda p: -p['year'])
    else:
        by_id = {p['id']: p for p in PUBLICATIONS}
        publications = [by_id[publication_id] for publication_id in publication_ids]
    for publication in publications:
        p = publication
        doi = 'https://doi.org/' + p['doi']
        authors = escape(p['authors']).replace('A. L. Croella', '<strong>A. L. Croella</strong>')
        venue_details = ', ' + escape(str(p['volume'])) if p.get('volume') else ''
        if p.get('issue'):
            venue_details += '(' + escape(str(p['issue'])) + ')'
        if p.get('article_number'):
            venue_details += ', article ' + escape(str(p['article_number']))
        elif p.get('pages'):
            venue_details += ', ' + escape(p['pages'])
        links = [f'<a href="{doi}">Published version ↗</a>']
        for link in p.get('links', []):
            url = link['url'] if link['url'].startswith('https://') else root + link['url']
            links.append(f'<a href="{escape(url, quote=True)}">{escape(link["label"])} ↗</a>')
        items.append(f'''<article class="publication" id="{escape(p['id'], quote=True)}" data-publication><time class="publication-year">{p['year']}</time><div><h3><a href="{doi}">{escape(p['title'])}</a></h3><p>{authors}</p><p class="publication-venue"><em>{escape(p['venue'])}</em>{venue_details}, {p['year']}</p><div class="publication-links">{''.join(links)}</div></div></article>''')
    return '\n'.join(items)


def course_overview(route, root):
    course = TEACHING[route.split('/')[1]]
    rows = []

    def row(label, value):
        rows.append('<div><dt>' + label + ':</dt><dd>' + value + '</dd></div>')

    if route.count('/') == 1:
        for label, key in [('Orario', 'schedule'), ('Periodo', 'period'), ('Aula', 'room')]:
            row(label, escape(course[key]))
        if course['online_url'] != course.get('classroom_url'):
            row('Lezioni online', '<a href="' + escape(course['online_url'], quote=True) + '">' + escape(course['online_label']) + ' ↗</a>')
    classroom = ''
    if course.get('classroom_url'):
        classroom = '<a href="' + escape(course['classroom_url'], quote=True) + '">Pagina del corso ↗</a> '
    classroom += '<span class="classroom-code">Codice: <code>' + escape(course['classroom_code']) + '</code></span>'
    row('Google Classroom', classroom)
    instructors = []
    for teacher in course['instructors']:
        name = escape(teacher['name'])
        if teacher.get('url'):
            url = root + teacher['url'] if teacher['url'].startswith('#') else teacher['url']
            name = '<a href="' + escape(url, quote=True) + '">' + name + '</a>'
        instructors.append(name)
    row('Docenti', ', '.join(instructors))
    if course.get('tutor'):
        row('Tutor', escape(course['tutor']))
    return '<div class="course-overview"><dl class="course-facts">' + ''.join(rows) + '</dl></div>'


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
        'root': root, 'awards': award_list(root),
        'featured_awards': award_list(root, featured=True),
        'all_publications': publication_list(root), 'publication_count': len(PUBLICATIONS),
        'selected_publications': publication_list(root, HOME_PUBLICATION_IDS),
        'research_cards': RESEARCH_CARDS.replace('{{root}}', root), 'year': datetime.now(timezone.utc).year,
        'navigation': navigation(section, root), 'title': escape(title),
        'canonical': SITE_URL + (route + '/' if route else ''),
        'lang': lang, 'page_class': 'home-page' if not route else 'inner-page teaching-page' if section == 'teaching' else 'inner-page',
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
    section = 'teaching'
    parent = 'teaching'
    breadcrumb = f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span aria-hidden="true">/</span><a href="{root}{parent}/">{parent.title()}</a></nav>'
    content = file.read_text(encoding='utf-8')
    notice = ''
    if route.startswith('teaching/') and '2627' not in route:
        notice = '<p class="archive-notice">Archived course page. Information and materials refer to the academic year shown above. <a href="' + root + 'teaching/">View current teaching →</a></p>'
    course_nav = ''
    if 'lab-ro-' in route and route.count('/') > 1:
        parent_route = '/'.join(route.split('/')[:2])
        links = []
        for suffix, name in [('', 'Overview'), ('/corso', 'Corso'), ('/materiale', 'Materiale'), ('/competizione', 'Competizione')]:
            active = ' aria-current="page"' if route == parent_route + suffix else ''
            links.append(f'<a href="{root}{parent_route}{suffix}/"{active}>{name}</a>')
        course_nav = '<nav class="course-navigation" aria-label="Course pages">' + ''.join(links) + '</nav>'
    overview = course_overview(route, root)
    subject = escape(TEACHING[route.split('/')[1]]['email_subject'])
    note = f'<p class="course-note">Per comunicazioni sul corso, indica <strong>«{subject}»</strong> nell’oggetto dell’email. <a href="{root}#contact">Contatti e ricevimento →</a></p>'
    body = f'<div class="page-heading">{breadcrumb}<p class="eyebrow">{escape(label)}</p><h1>{escape(title)}</h1><p class="page-intro">{escape(intro)}</p></div><div class="page-body">{notice}{course_nav}{overview}<div class="prose course-content">{content}</div>{note}</div>'
    pages.append(build_page(route, title, body, section, 'it' if section == 'teaching' else 'en'))

error_page = substitute(TEMPLATE, {
    'root': '/annaliviacroella/', 'lang': 'en', 'title': 'Page not found',
    'description': 'The requested page could not be found.',
    'canonical': SITE_URL + '404.html', 'page_class': 'inner-page',
    'year': datetime.now(timezone.utc).year,
    'navigation': navigation('', '/annaliviacroella/'),
    'content': '<div class="page-heading"><p class="eyebrow">404</p><h1>Page not found</h1><p class="page-intro">The page may have moved. Browse research, publications or teaching from the navigation above.</p></div><div class="page-body"><a class="button button-primary" href="/annaliviacroella/">Back to the homepage</a></div>',
})
(ROOT / '404.html').write_text(error_page, encoding='utf-8')
urls = [SITE_URL + (str(p.parent.relative_to(ROOT)).replace('\\', '/') + '/' if p.parent != ROOT else '') for p in pages]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join('<url><loc>' + escape(url) + '</loc></url>' for url in urls) + '\n</urlset>\n'
(ROOT / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
print(f'Built {len(pages)} pages, a custom 404 and the sitemap.')
