#!/usr/bin/env python3
"""
Piccolo server locale per l'editor del sito.

Avvio (oppure doppio click su «Modifica il sito.command»):
    python3 strumenti/editor_server.py

Apre nel browser l'editor dove puoi:
  - cambiare tutte le scritte del sito
  - aggiungere/togliere foto, video e canzoni
  - scrivere titoli e didascalie
  - salvare tutto direttamente nella cartella del sito

Tieni la finestra del Terminale aperta mentre usi l'editor.
Per chiudere: Ctrl+C nel Terminale (o chiudi la finestra).
"""
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unicodedata
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aggiorna  # noqa: E402

BASE_DIR = aggiorna.BASE_DIR
MEDIA_DIR = aggiorna.MEDIA_DIR
HOST = "127.0.0.1"

SERIE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".jfif"}
VIDEO_EXT = {".mp4", ".m4v", ".webm", ".mov", ".ogv"}
AUDIO_EXT = {".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac", ".opus"}
HEIC_EXT = {".heic", ".heif"}

BLOCCO = threading.Lock()


def aggiungi_mime():
    for tipo, ext in [
        ("image/webp", ".webp"), ("image/svg+xml", ".svg"), ("image/avif", ".avif"),
        ("font/woff2", ".woff2"),
        ("audio/mpeg", ".mp3"), ("audio/mp4", ".m4a"), ("audio/wav", ".wav"),
        ("audio/ogg", ".ogg"), ("audio/aac", ".aac"), ("audio/flac", ".flac"),
        ("audio/opus", ".opus"),
        ("video/mp4", ".mp4"), ("video/mp4", ".m4v"), ("video/webm", ".webm"),
        ("video/quicktime", ".mov"), ("video/ogg", ".ogv"),
    ]:
        mimetypes.add_type(tipo, ext)


def pulisci_nome(nome):
    nome = os.path.basename((nome or "").replace("\\", "/"))
    caratteri = []
    for ch in nome:
        if ch in "/\\\0":
            continue
        if unicodedata.category(ch).startswith("C"):
            continue
        caratteri.append(ch)
    nome = "".join(caratteri).strip().strip(".")
    nome = " ".join(nome.split())
    if not nome:
        nome = "file"
    radice, ext = os.path.splitext(nome)
    if len(radice) > 100:
        radice = radice[:100]
    return radice + ext


def categoria_da_estensione(nome):
    ext = os.path.splitext(nome)[1].lower()
    if ext in SERIE_EXT:
        return "foto"
    if ext in VIDEO_EXT:
        return "video"
    if ext in AUDIO_EXT:
        return "musica"
    return None


def nome_unico(cartella, nome):
    radice, ext = os.path.splitext(nome)
    candidato = nome
    i = 2
    while os.path.exists(os.path.join(cartella, candidato)):
        candidato = f"{radice} ({i}){ext}"
        i += 1
    return candidato


def ottimizza_foto(percorso, cartella, base_originale, ext):
    """Riduce e converte le foto in JPG leggero (max 1920 px lato lungo)."""
    base = base_originale.strip() or "foto"
    # GIF animati, WEBP e AVIF sono già leggeri: si lasciano come sono
    if ext in {".gif", ".webp", ".avif"}:
        dest = nome_unico(cartella, base + ext)
        shutil.move(percorso, os.path.join(cartella, dest))
        return dest, None
    sips = shutil.which("sips")
    if not sips:
        if ext in HEIC_EXT:
            return None, "Le foto HEIC richiedono macOS (sips). Convertile in JPG e riprova."
        dest = nome_unico(cartella, base + ext)
        shutil.move(percorso, os.path.join(cartella, dest))
        return dest, None
    tmp = tempfile.mkdtemp(prefix="natale_foto_")
    try:
        jpg_out = os.path.join(tmp, "foto.jpg")
        subprocess.run(
            [sips, "-Z", "1920", "-s", "format", "jpeg", "-s", "formatOptions", "80", percorso, "--out", jpg_out],
            check=True, capture_output=True, timeout=180,
        )
        if not os.path.isfile(jpg_out):
            return None, "Ottimizzazione foto non riuscita."
        usa_jpg = ext in HEIC_EXT or os.path.getsize(jpg_out) < os.path.getsize(percorso)
        if usa_jpg:
            dest = nome_unico(cartella, base + ".jpg")
            shutil.move(jpg_out, os.path.join(cartella, dest))
        else:
            dest = nome_unico(cartella, base + ext)
            shutil.move(percorso, os.path.join(cartella, dest))
        return dest, None
    except Exception as e:  # noqa: BLE001
        if ext in HEIC_EXT:
            return None, f"Conversione HEIC non riuscita ({e})."
        dest = nome_unico(cartella, base + ext)
        if os.path.isfile(percorso):
            shutil.move(percorso, os.path.join(cartella, dest))
        return dest, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def ottimizza_video(percorso, cartella, base_originale, ext):
    """Converte i video in MP4 H.264 720p, molto più leggero da caricare."""
    base = base_originale.strip() or "video"
    avconvert = shutil.which("avconvert")
    if not avconvert:
        if ext in {".webm", ".ogv"}:
            dest = nome_unico(cartella, base + ext)
            shutil.move(percorso, os.path.join(cartella, dest))
            return dest, None
        return None, "Conversione video automatica non disponibile su questo computer (serve macOS)."
    tmp = tempfile.mkdtemp(prefix="natale_video_")
    try:
        mp4_out = os.path.join(tmp, "video.mp4")
        subprocess.run(
            [avconvert, "-s", percorso, "-p", "Preset1280x720", "-o", mp4_out, "--replace"],
            check=True, capture_output=True, timeout=900,
        )
        if not os.path.isfile(mp4_out) or os.path.getsize(mp4_out) == 0:
            raise RuntimeError("conversione vuota")
        dest = nome_unico(cartella, base + ".mp4")
        shutil.move(mp4_out, os.path.join(cartella, dest))
        return dest, None
    except Exception as e:  # noqa: BLE001
        if ext in {".webm", ".ogv"}:
            dest = nome_unico(cartella, base + ext)
            shutil.move(percorso, os.path.join(cartella, dest))
            return dest, None
        return None, f"Conversione video non riuscita ({str(e)[:140]}). Prova con un MP4/MOV."
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def ottimizza_audio(percorso, cartella, base_originale, ext):
    """Converte i file audio pesanti (WAV, FLAC, ecc.) in M4A più leggero."""
    base = base_originale.strip() or "canzone"
    afconvert = shutil.which("afconvert")
    tmp = tempfile.mkdtemp(prefix="natale_audio_")
    try:
        if afconvert and ext != ".m4a":
            m4a_out = os.path.join(tmp, "brano.m4a")
            try:
                subprocess.run(
                    [afconvert, "-f", "m4af", "-d", "aac", "-b", "192000", percorso, m4a_out],
                    check=True, capture_output=True, timeout=600,
                )
            except Exception:  # noqa: BLE001
                m4a_out = None
            if m4a_out and os.path.isfile(m4a_out) and os.path.getsize(m4a_out) > 0:
                if os.path.getsize(m4a_out) < os.path.getsize(percorso):
                    dest = nome_unico(cartella, base + ".m4a")
                    shutil.move(m4a_out, os.path.join(cartella, dest))
                    return dest, None
        dest = nome_unico(cartella, base + ext)
        shutil.move(percorso, os.path.join(cartella, dest))
        return dest, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def stato_completo():
    """Restituisce tutto ciò che serve all'editor."""
    with BLOCCO:
        aggiorna.aggiorna_tutto(verbose=False)
    did = aggiorna.carica_didascalie()
    contenuti = aggiorna.carica_contenuti()

    def lista(categoria):
        cartella = os.path.join(MEDIA_DIR, categoria)
        presenti = set()
        if os.path.isdir(cartella):
            presenti = {n for n in os.listdir(cartella) if not n.startswith(".")}
        voci = []
        for nome, dati in did.get(categoria, {}).items():
            if nome in presenti:
                voci.append({"nome": nome, **dati})
        return voci

    problemi = []
    for categoria in ("foto", "video", "musica"):
        _, ignorati = aggiorna.elenca_file(categoria)
        for nome in ignorati:
            problemi.append(
                f"{categoria}/{nome}: formato non supportato dai browser, ignorato. "
                + ("Convertilo in JPG." if categoria == "foto" else
                   "Convertilo in MP4 (H.264)." if categoria == "video" else
                   "Convertilo in MP3/M4A.")
            )

    return {
        "contenuti": contenuti,
        "foto": lista("foto"),
        "video": lista("video"),
        "musica": lista("musica"),
        "problemi": problemi,
        "online": stato_online(),
    }


def esegui_git(*argomenti, timeout=240):
    return subprocess.run(
        ["git", "-C", BASE_DIR, *argomenti],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def stato_online():
    """Controlla se le modifiche locali sono già state inviate su GitHub."""
    if not os.path.isdir(os.path.join(BASE_DIR, ".git")):
        return {"configurato": False, "allineato": False, "dettaglio": "Pubblicazione automatica non configurata."}
    try:
        sporco = esegui_git("status", "--porcelain", timeout=15)
        if sporco.returncode != 0:
            return {"configurato": False, "allineato": False, "dettaglio": (sporco.stderr or "").strip()}
        avanti = esegui_git("rev-list", "--count", "@{u}..HEAD", timeout=15)
        da_inviare = 0
        if avanti.returncode == 0:
            try:
                da_inviare = int((avanti.stdout or "0").strip() or "0")
            except ValueError:
                da_inviare = 0
        allineato = not sporco.stdout.strip() and da_inviare == 0
        return {"configurato": True, "allineato": allineato}
    except Exception as e:  # noqa: BLE001
        return {"configurato": False, "allineato": False, "dettaglio": str(e)}


def pubblica_online(messaggio="Aggiorno il sito"):
    """Salva su Git e invia le modifiche su GitHub (il sito online si aggiorna da solo)."""
    if not os.path.isdir(os.path.join(BASE_DIR, ".git")):
        return {"ok": False, "messaggio": "Pubblicazione automatica non configurata."}
    if not shutil.which("git"):
        return {"ok": False, "messaggio": "Git non è installato su questo computer."}
    with BLOCCO:
        try:
            r = esegui_git("add", "-A", timeout=60)
            if r.returncode != 0:
                raise RuntimeError((r.stderr or r.stdout or "git add non riuscito").strip())

            r = esegui_git("diff", "--cached", "--quiet", timeout=30)
            if r.returncode == 1:
                c = esegui_git("commit", "-m", messaggio, timeout=60)
                if c.returncode != 0:
                    raise RuntimeError((c.stderr or c.stdout or "git commit non riuscito").strip())
            elif r.returncode != 0:
                raise RuntimeError((r.stderr or r.stdout or "git diff non riuscito").strip())

            a = esegui_git("rev-list", "--count", "@{u}..HEAD", timeout=15)
            if a.returncode == 0 and (a.stdout or "").strip() == "0":
                return {"ok": True, "messaggio": "Online era già aggiornato."}

            p = esegui_git("push", "origin", "main", timeout=300)
            if p.returncode != 0:
                dettaglio = (p.stderr or p.stdout or "git push non riuscito").strip()
                # messaggio più comprensibile per i problemi più comuni
                if "rejected" in dettaglio or "non-fast-forward" in dettaglio:
                    dettaglio = "Il sito online ha modifiche più recenti. Riprova tra poco o chiedi di riallineare il repository."
                elif "Authentication" in dettaglio or "could not read Username" in dettaglio:
                    dettaglio = "Accesso a GitHub non valido: esegui «gh auth login» nel Terminale."
                raise RuntimeError(dettaglio[:500])
            return {
                "ok": True,
                "messaggio": "Pubblicato online! GitHub impiega circa un minuto ad aggiornare il link.",
            }
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "messaggio": str(e)}


def normalizza_accesso(contenuti):
    """Sistema il codice d'accesso nella forma gg/mm/aaaa."""
    accesso = contenuti.get("accesso")
    if not isinstance(accesso, dict):
        return
    codice = str(accesso.get("codice") or "").strip()
    cifre = re.sub(r"\D", "", codice)
    if len(cifre) == 8:
        accesso["codice"] = f"{cifre[:2]}/{cifre[2:4]}/{cifre[4:]}"
    else:
        accesso["codice"] = codice
    accesso["attivo"] = accesso.get("attivo", True) is not False
    for chiave in ("occhiello", "titolo", "testo", "errore"):
        if accesso.get(chiave) is None:
            accesso[chiave] = ""
        else:
            accesso[chiave] = str(accesso[chiave])


def salva_configurazione(payload):
    contenuti = payload.get("contenuti")
    if not isinstance(contenuti, dict):
        raise ValueError("Testi mancanti o non validi.")

    normalizza_accesso(contenuti)

    with BLOCCO:
        with open(aggiorna.CONTENUTI_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(contenuti, f, ensure_ascii=False, indent=2)
            f.write("\n")

        did = aggiorna.carica_didascalie()
        ordini = payload.get("ordini") if isinstance(payload.get("ordini"), dict) else {}

        for categoria in ("foto", "video", "musica"):
            validi, _ = aggiorna.elenca_file(categoria)
            presenti = set(validi)
            esistenti = did.get(categoria, {})
            in_arrivo = payload.get(categoria)
            if not isinstance(in_arrivo, dict):
                in_arrivo = {}
            ordine = ordini.get(categoria) if isinstance(ordini.get(categoria), list) else []

            chiavi = []
            for nome in ordine:
                if nome in presenti and nome not in chiavi:
                    chiavi.append(nome)
            for nome in in_arrivo:
                if nome in presenti and nome not in chiavi:
                    chiavi.append(nome)
            for nome in esistenti:
                if nome in presenti and nome not in chiavi:
                    chiavi.append(nome)

            nuovo = {}
            for nome in chiavi:
                sorgente = in_arrivo.get(nome)
                if not isinstance(sorgente, dict):
                    sorgente = esistenti.get(nome, {})
                nuovo[nome] = aggiorna.normalizza_voce(categoria, sorgente)
            did[categoria] = nuovo

        with open(aggiorna.DIDASCALIE_PATH, "w", encoding="utf-8") as f:
            json.dump(did, f, ensure_ascii=False, indent=2)
            f.write("\n")

        aggiorna.aggiorna_tutto(verbose=False)

    return stato_completo()


def salva_upload(nome_originale, flusso, lunghezza):
    nome = pulisci_nome(nome_originale)
    ext = os.path.splitext(nome)[1].lower()
    radice = os.path.splitext(nome)[0]

    if ext in HEIC_EXT:
        categoria = "foto"
    else:
        categoria = categoria_da_estensione(nome)
    if categoria is None:
        if ext in aggiorna.NON_SUPPORTATE["foto"]:
            raise ValueError(f"Formato foto non supportato ({ext}). Usa JPG, PNG o WEBP.")
        if ext in aggiorna.NON_SUPPORTATE["video"]:
            raise ValueError(f"Formato video non supportato ({ext}). Usa MP4, MOV o WEBM.")
        if ext in aggiorna.NON_SUPPORTATE["musica"]:
            raise ValueError(f"Formato audio non supportato ({ext}). Usa MP3, M4A o WAV.")
        raise ValueError(f"Formato non riconosciuto ({ext or nome}). Usa JPG/PNG/HEIC, MP4/MOV, MP3/M4A/WAV.")

    tmp_dir = tempfile.mkdtemp(prefix="natale_upload_")
    tmp_file = os.path.join(tmp_dir, "upload" + (ext or ".bin"))

    try:
        rimasti = lunghezza
        with open(tmp_file, "wb") as out:
            while rimasti > 0:
                blocco = flusso.read(min(1024 * 1024, rimasti))
                if not blocco:
                    break
                out.write(blocco)
                rimasti -= len(blocco)
        if rimasti != 0:
            raise ValueError("Caricamento interrotto, riprova.")

        cartella = os.path.join(MEDIA_DIR, categoria)
        os.makedirs(cartella, exist_ok=True)

        if categoria == "foto":
            dest, errore = ottimizza_foto(tmp_file, cartella, radice, ext)
        elif categoria == "video":
            dest, errore = ottimizza_video(tmp_file, cartella, radice, ext)
        else:
            dest, errore = ottimizza_audio(tmp_file, cartella, radice, ext)
        if errore:
            raise ValueError(errore)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return dest


def elimina_file(tipo, nome):
    if tipo not in ("foto", "video", "musica"):
        raise ValueError("Tipo non valido.")
    nome = os.path.basename(nome or "")
    cartella = os.path.abspath(os.path.join(MEDIA_DIR, tipo))
    percorso = os.path.abspath(os.path.join(cartella, nome))
    if os.path.commonpath([cartella, percorso]) != cartella:
        raise ValueError("Percorso non valido.")
    if os.path.isfile(percorso):
        os.remove(percorso)
    with BLOCCO:
        aggiorna.aggiorna_tutto(verbose=False)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, fmt, *args):
        # log solo per le chiamate API, per non sporcare il Terminale
        if "/api/" in (self.path or ""):
            sys.stderr.write("[api] " + (fmt % args) + "\n")

    # ------------------------- risposte JSON -------------------------
    def invia_json(self, oggetto, codice=200):
        dati = json.dumps(oggetto, ensure_ascii=False).encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dati)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(dati)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def leggi_json(self):
        lunghezza = int(self.headers.get("Content-Length") or 0)
        if lunghezza <= 0 or lunghezza > 8 * 1024 * 1024:
            raise ValueError("Richiesta non valida.")
        corpo = self.rfile.read(lunghezza)
        return json.loads(corpo.decode("utf-8"))

    # ------------------------- GET -------------------------
    def do_GET(self):
        percorso = urlparse(self.path).path
        if percorso == "/api/stato":
            try:
                self.invia_json(stato_completo())
            except Exception as e:  # noqa: BLE001
                self.invia_json({"errore": str(e)}, 500)
            return
        if percorso == "/editor":
            self.send_response(302)
            self.send_header("Location", "/strumenti/editor.html")
            self.end_headers()
            return
        super().do_GET()

    # ------------------------- POST -------------------------
    def do_POST(self):
        percorso = urlparse(self.path).path
        try:
            if percorso == "/api/salva":
                payload = self.leggi_json()
                salva_configurazione(payload)
                pubblicazione = pubblica_online("Aggiorno i testi del sito")
                self.invia_json({"ok": True, "pubblicazione": pubblicazione, "stato": stato_completo()})
                return

            if percorso == "/api/elimina":
                payload = self.leggi_json()
                elimina_file(payload.get("tipo"), payload.get("nome"))
                pubblicazione = pubblica_online("Aggiorno i media del sito")
                self.invia_json({"ok": True, "pubblicazione": pubblicazione, "stato": stato_completo()})
                return

            if percorso == "/api/pubblica":
                pubblicazione = pubblica_online("Aggiorno i media del sito")
                self.invia_json({"ok": True, "pubblicazione": pubblicazione, "stato": stato_completo()})
                return

            if percorso == "/api/carica":
                qs = parse_qs(urlparse(self.path).query)
                nome = unquote((qs.get("nome") or [""])[0])
                lunghezza = int(self.headers.get("Content-Length") or 0)
                if lunghezza <= 0:
                    raise ValueError("File vuoto.")
                if lunghezza > 95 * 1024 * 1024:
                    raise ValueError(
                        "Il file supera 95 MB: GitHub non accetta file oltre 100 MB. "
                        "Comprimi il video o taglia la clip in parti più brevi."
                    )
                destinazione = salva_upload(nome, self.rfile, lunghezza)
                with BLOCCO:
                    aggiorna.aggiorna_tutto(verbose=False)
                self.invia_json({"ok": True, "nome": destinazione, "stato": stato_completo()})
                return

            self.invia_json({"errore": "Azione non riconosciuta."}, 404)
        except ValueError as e:
            self.invia_json({"errore": str(e)}, 400)
        except Exception as e:  # noqa: BLE001
            self.invia_json({"errore": f"Errore imprevisto: {e}"}, 500)

    # ------------------------- Range per audio/video -------------------------
    def send_head(self):
        if self.command == "GET" and self.headers.get("Range"):
            percorso = self.translate_path(self.path)
            if os.path.isfile(percorso):
                esito = self._range_head(percorso)
                if esito is not None:
                    return esito
        return super().send_head()

    def _range_head(self, percorso):
        try:
            dimensione = os.path.getsize(percorso)
            intestazione = self.headers.get("Range", "").strip()
            m = re.match(r"bytes=(\d*)-(\d*)$", intestazione)
            if not m or dimensione <= 0:
                return None
            inizio_s, fine_s = m.groups()
            if inizio_s == "" and fine_s == "":
                return None
            if inizio_s == "":
                lunghezza = int(fine_s)
                inizio = max(0, dimensione - lunghezza)
                fine = dimensione - 1
            else:
                inizio = int(inizio_s)
                fine = int(fine_s) if fine_s else dimensione - 1
                fine = min(fine, dimensione - 1)
            if inizio >= dimensione or inizio > fine:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{dimensione}")
                self.end_headers()
                return None
            f = open(percorso, "rb")
            f.seek(inizio)
            self._range_rimanenti = fine - inizio + 1
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(percorso))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {inizio}-{fine}/{dimensione}")
            self.send_header("Content-Length", str(self._range_rimanenti))
            self.end_headers()
            return f
        except OSError:
            return None

    def copyfile(self, source, outputfile):
        rimanenti = getattr(self, "_range_rimanenti", None)
        if rimanenti is None:
            return super().copyfile(source, outputfile)
        self._range_rimanenti = None
        try:
            while rimanenti > 0:
                blocco = source.read(min(64 * 1024, rimanenti))
                if not blocco:
                    break
                outputfile.write(blocco)
                rimanenti -= len(blocco)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    aggiungi_mime()
    server = None
    porta = None
    for tentativo in range(8787, 8805):
        try:
            server = ThreadingHTTPServer((HOST, tentativo), Handler)
            porta = tentativo
            break
        except OSError:
            continue
    if server is None:
        print("Nessuna porta libera trovata tra 8787 e 8804. Chiudi altri programmi e riprova.")
        sys.exit(1)

    indirizzo = f"http://{HOST}:{porta}"
    print("============================================================")
    print("  Editor del sito — Il nostro Natale")
    print("============================================================")
    print(f"  Sito in anteprima:  {indirizzo}/index.html")
    print(f"  Editor:             {indirizzo}/strumenti/editor.html")
    print()
    print("  Tieni questa finestra APERTA mentre modifichi il sito.")
    print("  Per chiudere l'editor: premi Ctrl+C qui dentro.")
    print("============================================================")
    try:
        aggiorna.aggiorna_tutto(verbose=False)
    except Exception as e:  # noqa: BLE001
        print(f"Attenzione: {e}")

    threading.Timer(0.7, lambda: webbrowser.open(f"{indirizzo}/strumenti/editor.html")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEditor chiuso. A presto!")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
