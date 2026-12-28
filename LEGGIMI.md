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

Premi **Salva e pubblica** (oppure ⌘S): le modifiche vengono salvate e inviate automaticamente online; dopo circa un minuto sono visibili al link del sito.
Se una categoria non ha ancora foto o video, il sito semplicemente non mostra nulla in quella sezione finché non carichi i tuoi file.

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

## 4. Il sito online

Il sito è già pubblicato su GitHub Pages:

**https://davideboga-debug.github.io/natale-insieme/**

Repository: <https://github.com/davideboga-debug/natale-insieme>

Dopo aver modificato il sito (con l'editor o a mano), per aggiornare la versione online basta aprire il Terminale nella cartella del sito ed eseguire:

```bash
git add -A
git commit -m "Aggiorno il sito"
git push
```

Dopo un minuto circa le modifiche saranno visibili al link qui sopra. Se aggiungi foto/video molto pesanti, ricorda che GitHub accetta file fino a 100 MB ciascuno.

> Il sito ha `robots.txt` e il tag `noindex`: i motori di ricerca non lo indicizzano, così resta un posto privato raggiungibile solo da chi ha il link. Il repository è pubblico perché GitHub Pages gratuito lo richiede: chiunque conosca il repository può vedere i file.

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
├── assets/                     font e favicon
├── strumenti/                  script e editor (aggiorna.py, editor_server.py, editor.html, genera_musica.py)
├── Modifica il sito.command    doppio click per aprire l'editor
└── LEGGIMI.md                  questo file
```
