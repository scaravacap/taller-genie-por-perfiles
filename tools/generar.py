"""Genera app/data/tracks.json y las guías en docs/ a partir de contenido/.

Uso:  python tools/generar.py
"""
import json
import re
from pathlib import Path

import sys
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from contenido import comun, track1_ciencia_datos, track2_ingenieria_bi, track3_negocio  # noqa: E402

TRACKS = [track1_ciencia_datos.TRACK, track2_ingenieria_bi.TRACK, track3_negocio.TRACK]
CAT = comun.APP["defaultCatalog"]


def validar():
    ids = set()
    for t in TRACKS:
        for i, s in enumerate(t["steps"], 1):
            assert s["id"] not in ids, f"id repetido: {s['id']}"
            ids.add(s["id"])
            s["stepNumber"] = i - 1
            assert s.get("prompt") or s.get("prompts") or s["id"].endswith("-0"), f"{s['id']} sin prompt"
    texto = json.dumps({"app": comun.APP, "tracks": TRACKS}, ensure_ascii=False)
    assert "—" not in texto, "hay rayas largas (em-dash) en el contenido"


def md_prompt(texto):
    return "\n".join("> " + linea if linea else ">" for linea in texto.replace("{catalogo}", CAT).split("\n"))


def guia(t):
    out = [f"# Track {t['numero']}. {t['title']}", "", f"**Herramienta:** {t['herramienta']} · **Duración:** {t['estimatedMinutes']} min · "
           f"**Esquemas:** {', '.join('`'+e+'`' for e in t['esquemas'])}", "", t["description"], "",
           f"Los prompts usan el catálogo `{CAT}`. Si usan otro, reemplácenlo.", ""]
    for s in t["steps"]:
        etiqueta = " (opcional)" if s.get("bonus") else ""
        out += [f"## {s['title']}{etiqueta}", "", f"*{s['tool']} · {s['minutes']} min*", "", s["description"].replace("{catalogo}", CAT), ""]
        if s.get("warningNote"):
            out += [f"**Atención.** {s['warningNote']}", ""]
        if s.get("prompt"):
            out += ["**Prompt**", "", md_prompt(s["prompt"]), ""]
        for p in s.get("prompts") or []:
            out += [f"**{p['etiqueta']}**", "", md_prompt(p["texto"]), "", f"Esperado: {p['esperado'].replace('{catalogo}', CAT)}", ""]
        if s.get("expectedOutput"):
            out += [f"**Resultado esperado.** {s['expectedOutput'].replace('{catalogo}', CAT)}", ""]
        for tip in s.get("tips") or []:
            out += [f"- {tip.replace('{catalogo}', CAT)}"]
        out += [""]
    out += ["## Preguntas frecuentes", ""]
    for f in t["faq"]:
        out += [f"**{f['question']}** {f['answer'].replace('{catalogo}', CAT)}", ""]
    return "\n".join(out)


def main():
    validar()
    datos = {"app": comun.APP, "tracks": TRACKS}
    destino = RAIZ / "app" / "data" / "tracks.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    nombres = {1: "TRACK_1_CIENCIA_DE_DATOS.md", 2: "TRACK_2_DATOS_BI.md", 3: "TRACK_3_NEGOCIO.md"}
    (RAIZ / "docs").mkdir(exist_ok=True)
    for t in TRACKS:
        (RAIZ / "docs" / nombres[t["numero"]]).write_text(guia(t) + "\n", encoding="utf-8")
    print("OK:", destino, "y", ", ".join(nombres.values()))
    for t in TRACKS:
        print(f"  Track {t['numero']}: {len(t['steps'])} pasos, {sum(s['minutes'] for s in t['steps'] if not s.get('bonus'))} min base, "
              f"{sum(s['minutes'] for s in t['steps'])} min con opcionales")


if __name__ == "__main__":
    main()
