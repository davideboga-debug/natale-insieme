# Il nostro Natale — sito personale

Un piccolo sito romantico con foto, video, didascalie e musica del vostro Natale.
Tutto è già pronto: devi solo aggiungere i tuoi ricordi e le tue canzoni.

## 1. Vedere il sito

Doppio click su **`index.html`**: si apre nel browser e funziona anche senza internet.

## 2. Modificare scritte, foto, video e musica (modo facile)

Doppio click su **`Modifica il sito.command`**.

Si apre una finestra del Terminale (tienila aperta) e parte l'editor nel browser. Da lì puoi:

- **cambiare tutte le scritte**: nomi, data, titolo della copertina, lettera, titoli della galleria, dedica finale, firma, scritta in fondo;
- **caricare le tue foto**: trascinale nella sezione *Foto* (JPG, PNG, WEBP, AVIF; anche HEIC da iPhone, vengono convertite in JPG automaticamente);
- **caricare i tuoi video**: trascinali nella sezione *Video* (MP4, MOV, WEBM);
- **caricare le canzoni che vuoi**: trascinale nella sezione *Musica* (MP3, M4A, WAV, OGG, FLAC);
- **scrivere titolo, didascalia e data** di ogni foto/video, e **titolo/artista** di ogni canzone;
- **riordinare** i ricordi con ↑ Su / ↓ Giù e **eliminare** quelli che non vuoi (comprese le melodie di esempio);
- mettere o togliere la neve e decidere se la musica parte al primo tocco.

Premi **Salva tutto** (oppure ⌘S), poi clicca **Apri il sito ↗** per vedere il risultato.
Finché non carichi la prima foto o il primo video, il sito mostra dei disegni segnaposto; spariscono da soli appena aggiungi i tuoi file.

Per chiudere l'editor: torna nel Terminale e premi `Ctrl+C`, poi chiudi la finestra.

## 3. Modificare a mano (se preferisci)

I file sono semplici e leggibili:

| Cosa vuoi cambiare | File |
| --- | --- |
| Tutte le scritte del sito (nomi, lettera, dedica, titoli…) | `contenuti.json` |
| Titoli, didascalie e date di foto/video; titoli e artisti delle canzoni | `didascalie.json` |
| Foto | cartella `media/foto/` |
| Video | cartella `media/video/` |
| Canzoni | cartella `media/musica/` |

Dopo aver modificato o aggiunto file a mano, esegui dal Terminale nella cartella del sito:

```bash
python3 strumenti/aggiorna.py
```

che rigenera `js/contenuti.js` e `js/galleria.js`. Poi ricarica `index.html`.

> Nota: `js/contenuti.js` e `js/galleria.js` sono generati automaticamente: non serve modificarli a mano.

### Formati e consigli

- **Foto**: JPG, PNG, WEBP, AVIF, GIF. Le foto HEIC dell'iPhone vanno convertite in JPG (l'editor lo fa da solo su Mac; a mano puoi usare Anteprima → Esporta, o `sips -s format jpeg foto.heic --out foto.jpg`).
- **Video**: MP4 (H.264), MOV, WEBM. I video iPhone in MOV vanno di solito bene; se un formato non parte, convertilo in MP4.
- **Musica**: MP3, M4A, WAV, OGG, FLAC. I file WAV occupano più spazio: per pubblicare online meglio MP3 o M4A.
- I nomi dei file possono contenere spazi e accenti.
- Le due melodie iniziali (`astro-del-ciel.wav`, `jingle-bells.wav`) sono generate da `strumenti/genera_musica.py`: puoi eliminarle dall'editor e mettere le tue canzoni.

## 4. Pubblicare online (facoltativo)

Il sito è statico (solo HTML/CSS/JS): va benissimo su GitHub Pages, Netlify, Vercel o Cloudflare Pages.

### GitHub Pages (se hai un account GitHub)

Crea un nuovo repository (es. `natale-insieme`), carica il contenuto di questa cartella nella radice del repository e in *Settings → Pages* scegli il branch `main`, cartella `/ (root)`. Dopo qualche minuto il sito sarà su:

```
https://<tuo-utente>.github.io/natale-insieme/
```

Dalla riga di comando:

```bash
git init -b main
git add .
git commit -m "Il nostro Natale"
git remote add origin https://github.com/<tuo-utente>/natale-insieme.git
git push -u origin main
```

### Netlify Drop

Vai su <https://app.netlify.com/drop> e trascina questa cartella nella pagina: ottieni subito un link (gratuito, serve un account per mantenerlo online).

## 5. Struttura del progetto

```
NataleInsieme/
├── index.html                  il sito
├── css/style.css               stile del sito
├── css/fonts.css               font incorporati (nessuna connessione esterna)
├── js/app.js                   logica del sito (galleria, lightbox, player, neve)
├── js/contenuti.js             generato da contenuti.json
├── js/galleria.js              generato da strumenti/aggiorna.py
├── contenuti.json              tutte le scritte
├── didascalie.json             titoli, didascalie e date dei media
├── media/foto · video · musica i tuoi file
├── assets/                     font, favicon, disegni segnaposto
├── strumenti/                  script e editor (aggiorna.py, editor_server.py, editor.html, genera_musica.py)
├── Modifica il sito.command    doppio click per aprire l'editor
└── LEGGIMI.md                  questo file
```
