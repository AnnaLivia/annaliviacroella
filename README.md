# Anna Livia Croella — academic website

Versione statica del sito personale, pubblicata con GitHub Pages:

**https://annalivia.github.io/academic-website/**

Il sito comprende la homepage, le pubblicazioni, il curriculum, la didattica, le pagine dei corsi e gli annunci. Le immagini sono salvate in `assets/`. I documenti e le risorse esterne (Google Drive, mappe, DOI e profili accademici) mantengono i collegamenti originali.

## Modificare il sito

- Homepage: `index.html`.
- Altre pagine: `index.html` nella cartella corrispondente, per esempio `publications/index.html` e `teaching/index.html`.
- Navigazione e adattamenti per schermi piccoli: `assets/site.css`.
- Le pagine conservano le regole grafiche del sito originale per riprodurne l'aspetto.

Le modifiche inviate al branch `main` vengono pubblicate automaticamente da GitHub Pages. In **Settings → Pages**, la sorgente è **Deploy from a branch**, branch **main**, cartella **/(root)**.

## Anteprima locale

Con Python installato, dalla cartella del repository:

```powershell
python -m http.server 8000
```

Aprire http://localhost:8000.

## Ripetere l'importazione

```powershell
python -m pip install -r requirements.txt
python scripts/migrate.py
```

Lo script importa le pagine pubbliche da https://annaliviacroella.site.uniroma1.it e usa una cache locale in `.cache/`. Per riscaricare una pagina, eliminare il relativo file di cache prima di eseguire lo script. **Una nuova importazione sovrascrive le modifiche manuali ai file HTML.**

Il sito non richiede Node.js, compilazione o un server applicativo. `.nojekyll` permette a GitHub Pages di servire direttamente i file statici.
