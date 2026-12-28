#!/usr/bin/env python3
"""
Aggiorna il sito.

Cosa fa:
  1. Guarda dentro media/foto, media/video e media/musica.
  2. Crea/aggiorna didascalie.json con una voce per ogni file
     (titolo, didascalia, data). Le didascalie già scritte vengono conservate.
  3. Genera js/galleria.js (foto, video, musica da mostrare).
  4. Genera js/contenuti.js a partire da contenuti.json (tutte le scritte).

Uso:
  python3 strumenti/aggiorna.py

Non servono librerie esterne: basta Python 3.
"""
import hashlib
import json
import os
import re
import sys
from urllib.parse import quote

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
DIDASCALIE_PATH = os.path.join(BASE_DIR, "didascalie.json")
CONTENUTI_JSON_PATH = os.path.join(BASE_DIR, "contenuti.json")
CONTENUTI_JS_PATH = os.path.join(BASE_DIR, "js", "contenuti.js")
GALLERIA_PATH = os.path.join(BASE_DIR, "js", "galleria.js")

ESTENSIONI = {
    "foto": {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".jfif"},
    "video": {".mp4", ".m4v", ".webm", ".mov", ".ogv"},
    "musica": {".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac", ".opus"},
}

# Estensioni che i browser non sanno mostrare (o che conviene convertire)
NON_SUPPORTATE = {
    "foto": {".heic", ".heif", ".tiff", ".tif", ".bmp", ".raw", ".dng"},
    "video": {".avi", ".mkv", ".wmv", ".flv", ".3gp"},
    "musica": {".wma", ".aiff", ".aif"},
}

# Titoli e didascalie iniziali per i contenuti dimostrativi
DEMO_MUSICA = {
    "astro-del-ciel.wav": {"titolo": "Astro del ciel", "artista": "Carillon"},
    "jingle-bells.wav": {"titolo": "Jingle Bells", "artista": "Carillon"},
}

SEGNAPOSTO_FOTO = [
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-1.svg",
        "titolo": "L'albero",
        "didascalia": "La sera in cui abbiamo acceso l'albero (e discusso su dove mettere la stella).",
        "data": "24 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-2.svg",
        "titolo": "Il paese illuminato",
        "didascalia": "Le luci del paese viste dal finestrino, con il freddo sulle mani e il tuo sorriso a scaldarmi.",
        "data": "24 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-3.svg",
        "titolo": "Cioccolata calda",
        "didascalia": "Due tazze, una coperta e mille discorsi iniziati e mai finiti.",
        "data": "25 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-4.svg",
        "titolo": "I regali",
        "didascalia": "Il momento dei pacchi: sapevo già che il regalo più bello eri tu.",
        "data": "25 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-5.svg",
        "titolo": "Le palline rosse",
        "didascalia": "Abbiamo decorato tutto, anche i posti più impossibili.",
        "data": "25 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/foto-6.svg",
        "titolo": "La ghirlanda",
        "didascalia": "Perché il nostro Natale merita una porta tutta sua.",
        "data": "26 dicembre",
    },
]

SEGNAPOSTO_VIDEO = [
    {
        "segnaposto": True,
        "src": "assets/segnaposto/video-1.svg",
        "titolo": "Luci e risate",
        "didascalia": "Il video che riguarderò mille volte.",
        "data": "25 dicembre",
    },
    {
        "segnaposto": True,
        "src": "assets/segnaposto/video-2.svg",
        "titolo": "Candele a cena",
        "didascalia": "La cena che non volevo finisse.",
        "data": "25 dicembre",
    },
]


def titolo_da_file(nome_file):
    base = os.path.splitext(nome_file)[0]
    base = base.replace("_", " ").replace("-", " ").strip()
    base = " ".join(base.split())
    if not base:
        return "Senza titolo"
    if base == base.lower():
        base = base[0].upper() + base[1:]
    return base


def elenca_file(categoria):
    cartella = os.path.join(MEDIA_DIR, categoria)
    if not os.path.isdir(cartella):
        return [], []
    validi, ignorati = [], []
    for nome in sorted(os.listdir(cartella)):
        if nome.startswith(".") or nome == ".DS_Store":
            continue
        percorso = os.path.join(cartella, nome)
        if not os.path.isfile(percorso):
            continue
        ext = os.path.splitext(nome)[1].lower()
        if ext in ESTENSIONI[categoria]:
            validi.append(nome)
        elif ext in NON_SUPPORTATE[categoria]:
            ignorati.append(nome)
    return validi, ignorati


def carica_didascalie():
    if not os.path.isfile(DIDASCALIE_PATH):
        return {"foto": {}, "video": {}, "musica": {}}
    try:
        with open(DIDASCALIE_PATH, "r", encoding="utf-8") as f:
            dati = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(f"ATTENZIONE: didascalie.json non è leggibile ({e}). Verrà ricreato.")
        dati = {"foto": {}, "video": {}, "musica": {}}
    for chiave in ("foto", "video", "musica"):
        if not isinstance(dati.get(chiave), dict):
            dati[chiave] = {}
    return dati


def carica_contenuti():
    if not os.path.isfile(CONTENUTI_JSON_PATH):
        return {}
    try:
        with open(CONTENUTI_JSON_PATH, "r", encoding="utf-8") as f:
            dati = json.load(f)
        return dati if isinstance(dati, dict) else {}
    except Exception as e:  # noqa: BLE001
        print(f"ATTENZIONE: contenuti.json non è leggibile ({e}).")
        return {}


def ordina_e_unisci(categoria, file_presenti, esistenti):
    """Mantiene l'ordine delle didascalie esistenti e aggiunge i nuovi file in coda."""
    presenti = set(file_presenti)
    ordinati = {}
    for nome in esistenti:
        if nome in presenti:
            ordinati[nome] = esistenti[nome]
    for nome in sorted(file_presenti):
        if nome not in ordinati:
            if categoria == "musica" and nome in DEMO_MUSICA:
                voce = dict(DEMO_MUSICA[nome])
            elif categoria == "musica":
                voce = {"titolo": titolo_da_file(nome), "artista": ""}
            else:
                voce = {"titolo": titolo_da_file(nome), "didascalia": "", "data": ""}
            ordinati[nome] = voce
    return ordinati


def normalizza_voce(categoria, voce):
    if not isinstance(voce, dict):
        voce = {}
    if categoria == "musica":
        return {
            "titolo": str(voce.get("titolo") or ""),
            "artista": str(voce.get("artista") or ""),
        }
    return {
        "titolo": str(voce.get("titolo") or ""),
        "didascalia": str(voce.get("didascalia") or ""),
        "data": str(voce.get("data") or ""),
    }


def percorsoSito(categoria, nome_file):
    return f"media/{categoria}/{quote(nome_file)}"


def genera_contenuti_js(contenuti=None):
    """Scrive js/contenuti.js a partire da contenuti.json."""
    if contenuti is None:
        contenuti = carica_contenuti()
    os.makedirs(os.path.dirname(CONTENUTI_JS_PATH), exist_ok=True)
    intestazione = (
        "/* ============================================================\n"
        "   FILE GENERATO AUTOMATICAMENTE da contenuti.json\n"
        "   Non modificare a mano: cambia contenuti.json (oppure usa\n"
        "   l'editor con «Modifica il sito.command») e rilancia\n"
        "   python3 strumenti/aggiorna.py\n"
        "   ============================================================ */\n"
    )
    with open(CONTENUTI_JS_PATH, "w", encoding="utf-8") as f:
        f.write(intestazione)
        f.write("window.CONTENUTI = ")
        json.dump(contenuti, f, ensure_ascii=False, indent=2)
        f.write(";\n")


def aggiorna_cache_busting():
    """Aggiunge ?v=<impronta> ai file di stile/script in index.html.

    Così, dopo una modifica, il browser non mostra la versione vecchia
    presa dalla cache.
    """
    index_path = os.path.join(BASE_DIR, "index.html")
    if not os.path.isfile(index_path):
        return
    with open(index_path, "r", encoding="utf-8") as f:
        html = f.read()
    nuovo = html
    for rel in ("css/style.css", "js/app.js", "js/contenuti.js", "js/galleria.js"):
        file_path = os.path.join(BASE_DIR, *rel.split("/"))
        if not os.path.isfile(file_path):
            continue
        with open(file_path, "rb") as f:
            versione = hashlib.sha1(f.read()).hexdigest()[:10]
        pattern = re.compile(r'((?:src|href)=")' + re.escape(rel) + r'(?:\?v=[0-9a-f]+)?"')
        nuovo = pattern.sub(lambda m: f'{m.group(1)}{rel}?v={versione}"', nuovo)
    if nuovo != html:
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(nuovo)


def aggiorna_tutto(verbose=True):
    """Rigenera didascalie.json, js/galleria.js e js/contenuti.js."""
    os.makedirs(MEDIA_DIR, exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, "js"), exist_ok=True)
    didascalie = carica_didascalie()

    risultati = {}
    problemi = []
    for categoria in ("foto", "video", "musica"):
        validi, ignorati = elenca_file(categoria)
        for nome in ignorati:
            problemi.append(
                f"{categoria}/{nome}: formato non supportato dai browser, ignorato. "
                + ("Convertilo in JPG." if categoria == "foto" else
                   "Convertilo in MP4 (H.264)." if categoria == "video" else
                   "Convertilo in MP3/M4A.")
            )
        uniti = ordina_e_unisci(categoria, validi, didascalie.get(categoria, {}))
        normalizzati = {k: normalizza_voce(categoria, v) for k, v in uniti.items()}
        didascalie[categoria] = normalizzati
        risultati[categoria] = (validi, normalizzati)

    # salva didascalie.json
    with open(DIDASCALIE_PATH, "w", encoding="utf-8") as f:
        json.dump(didascalie, f, ensure_ascii=False, indent=2)
        f.write("\n")

    foto_vere, foto_did = risultati["foto"]
    video_veri, video_did = risultati["video"]
    musica_vera, musica_did = risultati["musica"]

    foto_out = []
    for nome, v in foto_did.items():
        foto_out.append({
            "src": percorsoSito("foto", nome),
            "titolo": v["titolo"],
            "didascalia": v["didascalia"],
            "data": v["data"],
        })
    if not foto_out:
        foto_out = SEGNAPOSTO_FOTO

    video_out = []
    for nome, v in video_did.items():
        video_out.append({
            "src": percorsoSito("video", nome),
            "titolo": v["titolo"],
            "didascalia": v["didascalia"],
            "data": v["data"],
        })
    if not video_out:
        video_out = SEGNAPOSTO_VIDEO

    musica_out = []
    for nome, v in musica_did.items():
        musica_out.append({
            "src": percorsoSito("musica", nome),
            "titolo": v["titolo"],
            "artista": v["artista"],
        })

    dati = {"foto": foto_out, "video": video_out, "musica": musica_out}
    intestazione = (
        "/* ============================================================\n"
        "   FILE GENERATO AUTOMATICAMENTE da strumenti/aggiorna.py\n"
        "   Non modificare a mano: cambia le didascalie in didascalie.json\n"
        "   oppure aggiungi file in media/foto, media/video, media/musica\n"
        "   e rilancia:  python3 strumenti/aggiorna.py\n"
        "   ============================================================ */\n"
    )
    with open(GALLERIA_PATH, "w", encoding="utf-8") as f:
        f.write(intestazione)
        f.write("window.GALLERIA = ")
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    genera_contenuti_js()
    aggiorna_cache_busting()

    riepilogo = {
        "foto": len(foto_vere),
        "video": len(video_veri),
        "musica": len(musica_vera),
        "problemi": problemi,
    }

    if verbose:
        print("Sito aggiornato!")
        print(f"  Foto:   {riepilogo['foto']}" + ("  (mostro i segnaposto finché non ne aggiungi)" if not foto_vere else ""))
        print(f"  Video:  {riepilogo['video']}" + ("  (mostro i segnaposto finché non ne aggiungi)" if not video_veri else ""))
        print(f"  Musica: {riepilogo['musica']}")
        if problemi:
            print("\nFile ignorati:")
            for p in problemi:
                print(f"  - {p}")
        print("\nProssimi passi:")
        print("  1. Apri didascalie.json (o l'editor) e scrivi titolo, didascalia e data di ogni ricordo.")
        print("  2. Rilancia questo script e ricarica il sito nel browser.")

    return riepilogo


def main():
    aggiorna_tutto(verbose=True)


if __name__ == "__main__":
    main()
