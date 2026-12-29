# Il nostro Natale — sito personale

Un piccolo sito romantico con foto, video, didascalie e musica del vostro Natale.
Tutto è già pronto: devi solo aggiungere i tuoi ricordi e le tue canzoni.

## 1. Vedere il sito

Doppio click su **`index.html`**: si apre nel browser e funziona anche senza internet.

All'apertura compare una schermata con una scritta carina e il campo per la data speciale: bisogna scrivere **27/07/2026** per entrare. Si digitano solo i numeri: le barre `/` vengono inserite da sole. Una volta entrati, il sito ricorda il passaggio su quel dispositivo (per cambiare codice o spegnere questa schermata usa la sezione *Codice d'ingresso* nell'editor).

> Nota: è un cancello romantico, non una protezione informatica: il codice è dentro i file pubblici del sito, quindi resta visibile a chi apre il codice sorgente. Va benissimo per una sorpresa, non per dati davvero segreti.

## 2. Modificare scritte, foto, video e musica (modo facile)

Doppio click su **`Modifica il sito.command`**.

Si apre una finestra del Terminale (tienila aperta) e parte l'editor nel browser. Da lì puoi:

- **cambiare tutte le scritte**: nomi, data, titolo della copertina, lettera, titoli della galleria, dedica finale, firma, scritta in fondo;
- **cambiare il codice d'ingresso**: nella sezione *Codice d'ingresso* puoi modificare la data segreta, le scritte della schermata e anche spegnere il cancello;
- **caricare le tue foto**: trascinale nella sezione *Foto* (anche HEIC da iPhone): vengono ottimizzate automaticamente in JPG leggero (max 1920 px);
- **caricare i tuoi video**: trascinali nella sezione *Video* (MP4, MOV, WEBM): vengono convertiti automaticamente in MP4 H.264 720p più leggero;
- **caricare le canzoni che vuoi**: trascinale nella sezione *Musica* (MP3, M4A, WAV, OGG, FLAC): i file pesanti diventano M4A più leggero;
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

- **Foto**: JPG, PNG, WEBP, AVIF, GIF, HEIC. Se le carichi dall'editor vengono ottimizzate in automatico (JPG, max 1920 px). A mano puoi usare Anteprima → Esporta, o `sips -Z 1920 -s format jpeg -s formatOptions 80 foto.heic --out foto.jpg`.
- **Video**: MP4 (H.264), MOV, WEBM. Se li carichi dall'editor vengono convertiti in automatico in MP4 H.264 720p (molto più leggeri). I video HEVC 4K del telefono sono pesantissimi: meglio farli convertire dall'editor.
- **Musica**: MP3, M4A, WAV, OGG, FLAC. I file WAV/FLAC caricati dall'editor diventano M4A più leggeri.
- I nomi dei file possono contenere spazi e accenti.
- Le due melodie iniziali (`astro-del-ciel.wav`, `jingle-bells.wav`) sono generate da `strumenti/genera_musica.py`: puoi eliminarle dall'editor e mettere le tue canzoni.

## 4. Il sito online

Il sito è già pubblicato su GitHub Pages:

**https://davideboga-debug.github.io/natale-insieme/**

Repository: <https://github.com/davideboga-debug/natale-insieme>

Dopo aver modificato il sito dall'editor, la pubblicazione è automatica. Se invece modifichi i file a mano, esegui `python3 strumenti/aggiorna.py` e poi:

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
