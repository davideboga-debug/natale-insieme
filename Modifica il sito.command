#!/bin/bash
# Doppio click su questo file per aprire l'editor del sito.
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 non trovato su questo computer."
  echo "Installa Python 3 da python.org e riprova."
  read -n 1 -s -r -p "Premi un tasto per chiudere..."
  exit 1
fi

python3 strumenti/editor_server.py
