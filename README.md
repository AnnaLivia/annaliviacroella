# Anna Livia Croella

**[Visit the website](https://annalivia.github.io/annaliviacroella/)**

Personal academic website of Anna Livia Croella, tenure-track Assistant Professor at **Universitas Mercatorum**, Department of Engineering and Science, and Adjunct Professor at **DIAG, Sapienza University of Rome**.

The office remains at Sapienza: **Room A102, Via Ariosto 25, 00185 Rome, Italy**.

## Structure

- Research: themes, methods and selected work.
- Publications: searchable bibliography with DOI, code and project links.
- Software: MPSP, CAP, AVOC, TSRSP benchmark instances and SoS.
- Teaching: current course, previous academic years and course materials.
- CV: academic positions, education, awards and the full CV.
- Contact: institutional email, office hours and directions.

The visual design takes inspiration from [Fabio Furini's academic website](https://fabiofurini.github.io/), with an original layout and implementation. Existing course URLs are preserved; software resources link directly to their repositories.

## Edit and rebuild

The maintainable sources are in `content/`, the shared layout is in `templates/base.html`, and the styles are in `assets/academic.css`.

- Homepage: `content/home.html`.
- Publications: `content/publications.json`. Each entry has a stable `id` for links from research themes and software documentation. `HOME_PUBLICATION_IDS` in `scripts/build.py` selects and orders the three homepage highlights.
- Research, software, CV and course index: the corresponding file in `content/`.
- Individual course pages: `content/pages/`; `__` represents a directory separator.
- Shared navigation, footer and contact information: `templates/base.html`.
- Awards and distinctions: `content/awards.json`; `HOME_AWARD_IDS` in `scripts/build.py` selects the three compact homepage highlights.
- Course timetables, rooms, Classroom details, instructors and tutors: `content/teaching.json`. The shared layout places instructors and any tutor immediately after Google Classroom on each course page.
- Course labels and research summaries: `scripts/build.py`.

## Update the CV

Replace **`curriculum/cv.pdf`**, keeping this exact filename. The CV page links directly to this local PDF: no Google Drive link or HTML edit is needed when the PDF is replaced. The linked PDF is the current Italian public CV, generated from the local CV sources. Private variants and the original Word remain excluded from Git. There is no hardcoded update date to maintain separately.

## Address and publication status

The repository name is `annaliviacroella`; the GitHub account remains `AnnaLivia`. GitHub project Pages therefore uses `https://annalivia.github.io/annaliviacroella/`. A root address of `annaliviacroella.github.io` requires an account with that name (or a separately configured domain).

The repository is public and GitHub Pages publishes from branch `main`, directory `/`. The original `Immagini, loghi e altro/` folder remains local and excluded from Git. The title shown in browser tabs is **Anna Livia Croella**.

After editing, regenerate the published HTML:

```powershell
python scripts/build.py
```

The builder uses the Python standard library and does not access the network. Preview edits locally, then commit both source changes and generated HTML and push to `main`. GitHub Pages publishes the update automatically. Direct edits to generated `index.html` files are overwritten by the next build.

## Content organization

Each section owns its detailed information; the other pages link to it instead of repeating it:

| Section | Content |
| --- | --- |
| Home | Personal introduction, role, MATH-06/A sector, affiliations, research interests, three selected publications, three award highlights, contact details and office hours |
| Research | Research approach and detailed scientific themes |
| Publications | The eleven journal articles and teaching cases listed in the CV, with DOI links and associated resources |
| Software | Project catalogue with direct links to code, data and documentation in the repositories |
| Teaching | Current/past courses; each course owns its timetable, syllabus, assessment and materials |
| CV | Three most recent academic positions, PhD/MSc/BSc education, awards and full CV document |

The footer contains research profile links and a link to the contact section. Office details are maintained on the homepage. Course URLs are preserved; standalone project pages and the announcements archive have been removed.

For a local preview:

```powershell
python -m http.server 8000
```

Open http://localhost:8000. No Node.js, application server or Jekyll build is required.

## Assets and sources

- Portrait: owner-provided photograph, converted to monochrome with imagegen and encoded as JPEG for the homepage on 9 December 2026. Previous portrait preserved among the owner's local materials.
- Sapienza logo and teaching competition images: the owner's original website.
- Mercatorum logo: [official university website](https://www.unimercatorum.it/img/logo/logo.png), downloaded on 30 November 2026. The logo is used to identify the affiliation.
- Inter and Source Serif 4 fonts are served locally; their SIL Open Font License files are included in `assets/fonts/`.
- Bibliographic details for the two food donation teaching-case publications were checked against their DOI records.
- External resources such as Google Drive documents, Classroom pages, DOI records and research profiles retain their external links.

The site supports small screens, keyboard navigation, reduced motion, printing and a persistent light/dark theme. JavaScript enhances the navigation, publication search and colour theme; content remains readable without it.

## Repository contents

`assets/` contains only the images, fonts, licences, stylesheet and script used by the current pages. `content/`, `templates/` and `scripts/build.py` are the editable sources; the generated HTML is required for the static site.

The original **`Immagini, loghi e altro/`** folder is preserved locally and remains excluded from Git by `.gitignore`. Temporary imports, screenshots and caches are not part of the repository.

Academic positions and education on the CV page display the corresponding university logos. The Pisa logo is the official SVG from https://www.unipi.it/wp-content/uploads/Raggruppa-3020.svg, downloaded on 9 December 2026; Mercatorum and Sapienza reuse the existing local assets.

Homepage portrait: `assets/portrait-bw.jpg`; the circular crop is controlled by `.portrait` in `assets/academic.css`, with centered horizontal positioning and no lateral translation.
