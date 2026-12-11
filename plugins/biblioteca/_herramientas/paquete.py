"""Arranca un proyecto desde un paquete de la biblioteca, o recupera sus skills nuevas al cerrarlo.

Uso (desde la raiz de Claudios lib):
    python _herramientas/paquete.py arrancar <paquete> "<destino>" --valor clave=valor ... [--extra id ...]
    python _herramientas/paquete.py cerrar "<proyecto>" [--guardar id ...]

arrancar: rellena los placeholders en la plantilla y en los .md de skills/agents copiados; nunca sobrescribe; si hay conflictos no escribe nada y sale con código 2.
cerrar:   solo copia skills/agents NUEVOS a skills/propia/<id>/ (copiar, nunca mover).
"""
import argparse, hashlib, json, re, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class FaltanValores(Exception):
    def __init__(self, faltan):
        super().__init__("Faltan valores: " + ", ".join(faltan))
        self.faltan = faltan


def _index(raiz):
    d = json.loads((raiz / "index.json").read_text(encoding="utf-8"))
    return d.get("raiz", ""), {f["id"]: f for f in d["fichas"]}


def _local(raiz, raiz_txt, ruta):
    """Ruta de Windows del índice -> ruta en esta máquina."""
    rel = ruta[len(raiz_txt):] if raiz_txt and ruta.startswith(raiz_txt) else ruta
    return raiz.joinpath(*[x for x in re.split(r"[\\/]", rel) if x])


def _destinos(raiz, raiz_txt, f):
    """[(origen, destino relativo)] de una skill, regla o agent."""
    src = _local(raiz, raiz_txt, f["origen"]["ruta_copia"])
    if f["tipo"] == "agent":
        return [(src, Path(".claude/agents") / (f["id"] + ".md"))]
    if src.name == "SKILL.md":
        return [(x, Path(".claude/skills") / f["id"] / x.relative_to(src.parent)) for x in sorted(src.parent.rglob("*")) if x.is_file()]
    return [(src, Path(".claude/skills") / f["id"] / src.name)]


def arrancar(raiz, paquete_id, destino, valores, extra=()):
    raiz, destino = Path(raiz), Path(destino)
    raiz_txt, fichas = _index(raiz)
    pid = paquete_id if paquete_id in fichas else "paquete-" + paquete_id
    pk = fichas.get(pid)
    if not pk or pk.get("tipo") != "paquete":
        raise KeyError(f"No existe el paquete '{paquete_id}'")
    faltan = [p for p in pk.get("placeholders", []) if p not in valores]
    opciones = pk.get("opciones", {})
    faltan += [f"{k} (si/no)" for k in opciones if str(valores.get(k, "")).lower() not in ("si", "sí", "no")]
    if faltan:
        raise FaltanValores(faltan)
    valores = dict(valores)
    libres = []
    for k, o in opciones.items():
        si = str(valores[k]).lower() in ("si", "sí")
        valores["regla-" + k] = o["texto_si"] if si else o["texto_no"]
        if si:
            libres += o.get("permisos", [])
    pl = raiz / "paquetes" / pid / "plantilla"
    if not pl.is_dir():
        raise FileNotFoundError(f"No existe la plantilla {pl}")
    plan = [(x, x.relative_to(pl), True) for x in sorted(pl.rglob("*")) if x.is_file()]
    omitidos = []
    for i in list(pk.get("skills", [])) + list(pk.get("agents", [])) + list(extra):
        if i not in fichas or not fichas[i]["origen"].get("ruta_copia"):
            omitidos.append(i)
            continue
        plan += [(s, d, s.suffix == ".md") for s, d in _destinos(raiz, raiz_txt, fichas[i])]
    conflictos = sorted({str(d).replace("\\", "/") for _, d, _ in plan if (destino / d).exists()})
    if conflictos:
        return {"copiados": [], "omitidos": omitidos, "conflictos": conflictos}
    copiados = []
    for s, d, rellenar in plan:
        t = destino / d
        t.parent.mkdir(parents=True, exist_ok=True)
        if rellenar:
            try:
                txt = s.read_text(encoding="utf-8")
                for k, v in valores.items():
                    txt = txt.replace(f"<{k}>", v)
                t.write_text(txt, encoding="utf-8")
            except UnicodeDecodeError:
                shutil.copyfile(s, t)
        else:
            shutil.copyfile(s, t)
        copiados.append(str(d).replace("\\", "/"))
    st = destino / ".claude" / "settings.json"
    if libres and st.exists():
        cfg = json.loads(st.read_text(encoding="utf-8"))
        pm = cfg.setdefault("permissions", {})
        pm["ask"] = [x for x in pm.get("ask", []) if x not in libres]
        pm["allow"] = pm.get("allow", []) + [x for x in libres if x not in pm.get("allow", [])]
        st.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"copiados": copiados, "omitidos": omitidos, "conflictos": []}


def _md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def _descripcion(p):
    m = re.search(r"^description:\s*(.+)$", Path(p).read_text(encoding="utf-8", errors="replace"), re.M)
    return m.group(1).strip() if m else ""


def cerrar(raiz, proyecto, guardar=()):
    raiz, proyecto = Path(raiz), Path(proyecto)
    raiz_txt, fichas = _index(raiz)
    hallados = {}
    for s in sorted((proyecto / ".claude/skills").glob("*/SKILL.md")):
        hallados[s.parent.name] = ("skill", s)
    for a in sorted((proyecto / ".claude/agents").glob("*.md")):
        hallados[a.stem] = ("agent", a)
    r = {"nuevas": [], "modificadas": [], "iguales": [], "guardadas": []}
    for i, (tipo, p) in sorted(hallados.items()):
        if i not in fichas:
            r["nuevas"].append(i)
            continue
        lib = _local(raiz, raiz_txt, fichas[i]["origen"].get("ruta_copia", ""))
        r["iguales" if lib.is_file() and _md5(lib) == _md5(p) else "modificadas"].append(i)
    nuevas_inv = []
    for i in guardar:
        if i not in r["nuevas"]:
            continue
        tipo, p = hallados[i]
        d = raiz / "skills" / "propia" / i
        if d.exists():
            continue
        if tipo == "skill":
            shutil.copytree(p.parent, d)
            nombre = "SKILL.md"
        else:
            d.mkdir(parents=True)
            shutil.copyfile(p, d / p.name)
            nombre = p.name
        nuevas_inv.append({"id": i, "nombre": i, "tipo": tipo, "clase": "propia", "proyecto": proyecto.name,
                           "ruta_original": "", "ruta_copia": f"{raiz_txt}\\skills\\propia\\{i}\\{nombre}",
                           "categoria": "", "dominio": "", "stack": [], "dependencias": [], "reutilizable": "media",
                           "cuando_usarla": _descripcion(p), "descripcion": "", "md5": _md5(p)[:8]})
        r["guardadas"].append(i)
    if nuevas_inv:
        inv = raiz / "inventario.json"
        (raiz / "_local").mkdir(exist_ok=True)
        shutil.copyfile(inv, raiz / "_local" / "inventario.backup.json")
        datos = json.loads(inv.read_text(encoding="utf-8"))
        inv.write_text(json.dumps(datos + nuevas_inv, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raiz", default=str(RAIZ))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("arrancar")
    a.add_argument("paquete"); a.add_argument("destino")
    a.add_argument("--valor", action="append", default=[], help="clave=valor")
    a.add_argument("--extra", action="append", default=[])
    c = sub.add_parser("cerrar")
    c.add_argument("proyecto")
    c.add_argument("--guardar", action="append", default=[])
    o = ap.parse_args(argv)
    try:
        if o.cmd == "arrancar":
            vals = dict(v.split("=", 1) for v in o.valor)
            r = arrancar(o.raiz, o.paquete, o.destino, vals, o.extra)
        else:
            r = cerrar(o.raiz, o.proyecto, o.guardar)
    except (FaltanValores, KeyError, FileNotFoundError) as e:
        print(json.dumps({"error": str(e).strip("'\"")}, ensure_ascii=False))
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 2 if r.get("conflictos") else 0


if __name__ == "__main__":
    sys.exit(main())
