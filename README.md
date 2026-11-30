# Anna Livia Croella — academic website

**[Visit the website](https://annalivia.github.io/academic-website/)**

Personal academic website of Anna Livia Croella, tenure-track Assistant Professor at **Universitas Mercatorum**, Faculty of Technological and Innovation Sciences, also affiliated with **DIAG, Sapienza University of Rome**.

The office remains at Sapienza: **Room A102, Via Ariosto 25, 00185 Rome, Italy**.

## Structure

- Research: themes, methods and selected work.
- Publications: searchable bibliography with DOI, code and project links.
- Software: AVOC, TSRSP benchmark instances and SoS.
- Teaching: current course, previous academic years and course materials.
- CV: appointments, education, awards and the full CV.
- Contact: institutional email, office hours and directions.

The visual design takes inspiration from [Fabio Furini's academic website](https://fabiofurini.github.io/), with an original layout and implementation. All existing course and project URLs are preserved.

## Edit and rebuild

The maintainable sources are in `content/`, the shared layout is in `templates/base.html`, and the styles are in `assets/academic.css`.

- Homepage: `content/home.html`.
- Publications: `content/publications.json` (set `selected: false` to omit an item from the homepage).
- Research, software, CV and course index: the corresponding file in `content/`.
- Individual course/project pages: `content/pages/`; `__` represents a directory separator.
- Shared navigation, footer and contact information: `templates/base.html`.
- Course metadata and shared awards/research summaries: `scripts/build.py`.

After editing, regenerate the published HTML:

```powershell
python scripts/build.py
```

The builder uses the Python standard library and does not access the network. Commit both source changes and generated HTML, then push to `main`. **GitHub Pages publishes from `main`, directory `/`.** Direct edits to generated `index.html` files are overwritten by the next build.

For a local preview:

```powershell
python -m http.server 8000
```

Open http://localhost:8000. No Node.js, application server or Jekyll build is required.

## Assets and sources

- Portrait, Sapienza logo and existing teaching/project materials: the owner's original website.
- Mercatorum logo: [official university website](https://www.unimercatorum.it/img/logo/logo.png), downloaded on 30 November 2026. The logo is used to identify the affiliation.
- Inter and Source Serif 4 fonts are served locally; their SIL Open Font License files are included in `assets/fonts/`.
- Bibliographic details for the two food donation teaching-case publications were checked against their DOI records.
- External resources such as Google Drive documents, Classroom pages, DOI records and research profiles retain their external links.

The site supports small screens, keyboard navigation, reduced motion, printing and a persistent light/dark theme. JavaScript enhances the navigation, publication search and colour theme; content remains readable without it.
