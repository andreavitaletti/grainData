#!/usr/bin/env python3
"""
Estrae da ricette.json tutte le ricette in cui compare la parola "riso"
(negli ingredienti, nel nome o nel procedimento) e le salva in
ricette_riso.json.

Uso:
    python3 estrai_ricette_riso.py [ricette.json] [ricette_riso.json]
"""
import json
import re
import sys

RISO_RE = re.compile(r"\briso\b", re.IGNORECASE)


def contiene_riso(ricetta: dict) -> bool:
    testo = " ".join([
        ricetta.get("name", ""),
        " ".join(ricetta.get("ingredients", [])),
        ricetta.get("process", ""),
    ])
    return bool(RISO_RE.search(testo))


def main():
    input_path = sys.argv[1] if len(sys.argv) > 1 else "ricette.json"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "ricette_riso.json"

    with open(input_path, encoding="utf-8") as f:
        ricette = json.load(f)

    ricette_riso = [r for r in ricette if contiene_riso(r)]

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(ricette_riso, f, ensure_ascii=False, indent=2)

    print(f"Trovate {len(ricette_riso)} ricette su {len(ricette)} totali.")
    print(f"Salvate in {output_path}")


if __name__ == "__main__":
    main()
