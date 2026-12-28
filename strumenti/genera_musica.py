#!/usr/bin/env python3
"""
Genera due dolci melodie di sottofondo in stile carillon (WAV),
usando melodie natalizie di pubblico dominio:
  - Astro del ciel (Silent Night)
  - Jingle Bells

Non serve installare nulla: usa solo la libreria standard di Python.
Esegui:  python3 strumenti/genera_musica.py
I file vengono salvati in media/musica/ e puoi sostituirli con le tue canzoni.
"""
import math
import os
import random
import struct
import wave
from array import array

SR = 32000  # frequenza di campionamento
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "media", "musica")

NOTE_INDEX = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def midi(name):
    """Converte una nota tipo 'A4' o 'F#3' nel numero MIDI."""
    pitch = name[:-1]
    octave = int(name[-1])
    return 12 * (octave + 1) + NOTE_INDEX[pitch]


def hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def add_bell(buf, start, freq, dur, amp=0.5, sample_rate=SR, warm=False):
    """Aggiunge una nota di carillon: parziali armoniche con decadimento esponenziale."""
    n = int(dur * sample_rate)
    start_i = int(start * sample_rate)
    if start_i >= len(buf):
        return
    if start_i + n > len(buf):
        n = len(buf) - start_i
    if n <= 0:
        return
    # parziali: (moltiplicatore, ampiezza, decadimento relativo)
    parts = [
        (1.0, 1.00, 1.00),
        (2.0, 0.38, 1.45),
        (3.0, 0.16, 2.00),
        (4.0, 0.09, 2.60),
        (5.4, 0.05, 3.40),
    ]
    if warm:
        parts = [(1.0, 1.0, 1.0), (2.0, 0.22, 1.5), (3.0, 0.06, 2.2)]
    two_pi = 2.0 * math.pi
    base_tau = 0.85 if freq < 800 else 0.6
    inv_sr = 1.0 / sample_rate
    att = int(0.006 * sample_rate)
    for mult, pa, dec in parts:
        f = freq * mult
        if f > sample_rate / 2 - 100:
            continue
        w = two_pi * f
        tau = base_tau / dec
        a = amp * pa
        for i in range(n):
            t = i * inv_sr
            env = math.exp(-t / tau)
            if i < att:
                env *= i / att
            buf[start_i + i] += a * env * math.sin(w * t)
    # leggero rumore "meccanico" all'attacco del carillon
    rnd = random.Random(int(freq * 13) + start_i)
    rn = min(n, int(0.02 * sample_rate))
    for i in range(rn):
        buf[start_i + i] += amp * 0.05 * rnd.uniform(-1, 1) * (1 - i / rn)


def add_pad(buf, start, midis, dur, amp=0.07, sample_rate=SR):
    """Accordo morbido di sottofondo (sinusoidi con attacco e rilascio lenti)."""
    n = int(dur * sample_rate)
    start_i = int(start * sample_rate)
    if start_i >= len(buf):
        return
    if start_i + n > len(buf):
        n = len(buf) - start_i
    if n <= 0:
        return
    two_pi = 2.0 * math.pi
    inv_sr = 1.0 / sample_rate
    att = int(min(0.6, dur * 0.3) * sample_rate)
    rel = int(min(0.7, dur * 0.35) * sample_rate)
    freqs = [hz(m) for m in midis]
    for i in range(n):
        env = 1.0
        if i < att:
            env = i / att
        if i > n - rel:
            env = max(0.0, (n - i) / rel)
        t = i * inv_sr
        s = 0.0
        for f in freqs:
            s += math.sin(two_pi * f * t) + 0.25 * math.sin(two_pi * f * 2.0 * t)
        buf[start_i + i] += amp * env * s / max(1, len(freqs))


def add_echo(buf, delay=0.19, gain=0.22, sample_rate=SR):
    """Un paio di riverberi semplici per dare profondita'."""
    d1 = int(delay * sample_rate)
    d2 = int(delay * 1.7 * sample_rate)
    d3 = int(delay * 2.6 * sample_rate)
    n = len(buf)
    for i in range(n):
        v = buf[i]
        if i + d1 < n:
            buf[i + d1] += v * gain
        if i + d2 < n:
            buf[i + d2] += v * gain * 0.55
        if i + d3 < n:
            buf[i + d3] += v * gain * 0.3


def save_wav(name, buf, sample_rate=SR):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    # normalizza e applica un morbido limitatore
    peak = max(1e-9, max(abs(x) for x in buf))
    target = 0.82
    scale = target / peak
    pcm = array("h")
    for x in buf:
        y = x * scale
        # soft clip
        if y > 0.95:
            y = 0.95 + (y - 0.95) * 0.15
        elif y < -0.95:
            y = -0.95 + (y + 0.95) * 0.15
        pcm.append(int(max(-1.0, min(1.0, y)) * 32767))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())
    print(f"Creato {path}  ({len(buf) / sample_rate:.1f}s, {os.path.getsize(path) / 1024 / 1024:.1f} MB)")


# ---------------------------------------------------------------- Astro del ciel
def astro_del_ciel():
    bpm = 72.0
    beat = 60.0 / bpm
    eighth = beat / 2.0
    bar = 3 * beat

    melody_bars = [
        # (nota, durata in ottavi) - 6 ottavi per battuta
        [("G4", 3), ("A4", 1), ("G4", 2)],
        [("E4", 6)],
        [("G4", 3), ("A4", 1), ("G4", 2)],
        [("E4", 6)],
        [("D5", 3), ("D5", 1), ("B4", 2)],
        [("C5", 6)],
        [("C5", 3), ("G4", 1), ("A4", 2)],
        [("C5", 3), ("B4", 1), ("A4", 2)],
        [("G4", 3), ("A4", 1), ("G4", 2)],
        [("E4", 6)],
        [("C5", 3), ("G4", 1), ("A4", 2)],
        [("C5", 3), ("B4", 1), ("A4", 2)],
        [("G4", 3), ("A4", 1), ("G4", 2)],
        [("E4", 6)],
        [("D5", 3), ("D5", 1), ("F5", 2)],
        [("D5", 3), ("B4", 1), ("C5", 2)],
        [("E5", 3), ("C5", 1), ("G4", 2)],
        [("E4", 2), ("G4", 1), ("F4", 1), ("D4", 2)],
        [("C5", 6)],
    ]
    chords = [
        ["C3", "G3", "C4", "E4"],  # C
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
        ["G2", "D3", "G3", "B3"],  # G
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
        ["A2", "E3", "A3", "C4"],  # Am
        ["G2", "D3", "G3", "B3"],
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
        ["A2", "E3", "A3", "C4"],
        ["G2", "D3", "G3", "B3"],
        ["C3", "G3", "C4", "E4"],
        ["G2", "D3", "F3", "B3"],  # G7
        ["G2", "D3", "F3", "B3"],
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
        ["C3", "G3", "C4", "E4"],
    ]

    total = (len(melody_bars) + 2) * bar + 2.0
    buf = array("d", [0.0]) * int(total * SR)

    # introduzione: arpeggio morbido
    t0 = 0.0
    intro = ["C3", "G3", "C4", "E4", "G4", "E4"]
    for i, n in enumerate(intro):
        add_bell(buf, t0 + i * eighth, hz(midi(n)), 1.4, amp=0.20, warm=True)
    add_pad(buf, 0.0, [midi("C3"), midi("G3"), midi("E4")], bar, amp=0.05)

    # melodia + accompagnamento
    cursor = bar
    for idx, notes in enumerate(melody_bars):
        chord = [midi(n) for n in chords[idx]]
        add_pad(buf, cursor, chord, bar, amp=0.045)
        # arpeggio: basso + accordo
        arp = [chord[0], chord[1], chord[2], chord[3], chord[2], chord[1]]
        for i, m in enumerate(arp):
            add_bell(buf, cursor + i * eighth, hz(m), 1.2, amp=0.16, warm=True)
        # melodia
        t = cursor
        for name, dur in notes:
            add_bell(buf, t, hz(midi(name)), min(2.4, dur * eighth + 0.9), amp=0.46)
            t += dur * eighth
        cursor += bar

    # chiusura
    for i, n in enumerate(["C3", "G3", "C4", "E4", "G4", "C5"]):
        add_bell(buf, cursor + i * eighth, hz(midi(n)), 2.2, amp=0.22, warm=(i < 4))
    add_pad(buf, cursor, [midi("C3"), midi("G3"), midi("C4"), midi("E4")], bar + 1.5, amp=0.05)

    add_echo(buf, delay=0.21, gain=0.20)
    # dissolvenza finale
    fade = int(1.6 * SR)
    for i in range(fade):
        buf[len(buf) - 1 - i] *= i / fade
    save_wav("astro-del-ciel.wav", buf)


# ---------------------------------------------------------------- Jingle Bells
def jingle_bells():
    bpm = 116.0
    beat = 60.0 / bpm
    total = (4 + 64 + 4) * beat + 2.0
    buf = array("d", [0.0]) * int(total * SR)

    # melodia in quarti: (nota, battiti) - 4 battiti per battuta
    melody = [
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C6", 1), ("D6", 1),
        ("E6", 4),
        ("F5", 1), ("F5", 1), ("F5", 2),
        ("F5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1),
        ("D5", 2), ("G5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C6", 1), ("D6", 1),
        ("E6", 4),
        ("F5", 1), ("F5", 1), ("F5", 2),
        ("F5", 1), ("E5", 1), ("E5", 2),
        ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1),
        ("C6", 4),
    ]
    chords = ["C", "C", "C", "C", "F", "C", "Dm", "G", "C", "C", "C", "C", "F", "C", "G", "C"]
    chord_notes = {
        "C": ["C3", "E3", "G3", "C4"],
        "F": ["F2", "C3", "F3", "A3"],
        "G": ["G2", "B2", "D3", "G3"],
        "Dm": ["D3", "F3", "A3", "D4"],
    }

    # intro di una battuta
    intro = ["C3", "G3", "C4", "E4"]
    for i, n in enumerate(intro):
        add_bell(buf, i * beat * 0.5, hz(midi(n)), 1.1, amp=0.18, warm=True)

    start = 4 * beat
    # melodia (una volta)
    t = start
    for name, d in melody:
        add_bell(buf, t, hz(midi(name)), min(1.9, d * beat + 0.7), amp=0.40)
        t += d * beat
    end_melody = t

    # accompagnamento per 16 battute
    for b in range(16):
        cn = chord_notes[chords[b % len(chords)]]
        bar_start = start + b * 4 * beat
        add_pad(buf, bar_start, [midi(n) for n in cn], 4 * beat, amp=0.04)
        arp = [cn[0], cn[1], cn[2], cn[3]]
        for i in range(8):
            add_bell(buf, bar_start + i * beat * 0.5, hz(midi(arp[i % 4])), 0.9, amp=0.13, warm=True)

    # piccola coda
    tail_start = max(end_melody, start + 16 * 4 * beat)
    for i, n in enumerate(["C3", "G3", "C4", "E4", "G4", "C5"]):
        add_bell(buf, tail_start + i * beat * 0.5, hz(midi(n)), 1.8, amp=0.20, warm=(i < 3))

    add_echo(buf, delay=0.17, gain=0.18)
    fade = int(1.5 * SR)
    for i in range(fade):
        buf[len(buf) - 1 - i] *= i / fade
    save_wav("jingle-bells.wav", buf)


if __name__ == "__main__":
    random.seed(7)
    print("Sintetizzo le melodie di sottofondo...")
    astro_del_ciel()
    jingle_bells()
    print("Fatto! Ora puoi sostituirle con le tue canzoni in media/musica/ e rilanciare:")
    print("  python3 strumenti/aggiorna.py")
