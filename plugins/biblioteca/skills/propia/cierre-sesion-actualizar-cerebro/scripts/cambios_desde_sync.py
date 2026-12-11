#!/usr/bin/env python3
"""Qué cambió en el repo desde la última sincronización del cerebro de Obsidian (SOLO LECTURA).

Uso (desde cualquier carpeta dentro del repo):
    python .claude/skills/cierre-sesion-actualizar-cerebro/scripts/cambios_desde_sync.py [--desde <commit|AAAA-MM-DD>]

Sin --desde, lee la fecha/commit de sincronización de `cerebro-obsidian/00 Home.md`
(formato recomendado: "Sincronizado hasta commit `0000002` (AAAA-MM-DD)").
Lista los commits posteriores (todas las ramas locales) y los cambios sin commitear, y agrupa los
archivos tocados según la nota del vault que probablemente hay que revisar.
"""
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"}

# Orden importa: la primera coincidencia gana.
# EJEMPLO: adapta los patrones a los módulos (notas del cerebro) de tu <proyecto>.
MODULOS = [
    (r"<IgnorarEsto>", None),
    (r"AdminDashboard", "Modulo Dashboard Administrativo"),
    (r"Record", "Modulo Captura de Resultados"),
    (r"Account|Login|UserAccount", "Modulo Cuentas y Autenticacion"),
    (r"Item", "Modulo Gestion de <Entidad>"),
    (r"Area|Catalog|Department|Position", "Modulo Catalogos Administrativos"),
]
ARQUITECTURA = [
    (r"^Infrastructure/(AppDbContext\.cs|Migrations/)", "Entity Framework y Base de Datos"),
    (r"^Web/Program\.cs$", "Capa Web (+ Autenticacion y Autorizacion si cambió Identity/políticas)"),
]
IGNORAR = re.compile(r"(^|/)(bin|obj)/|\.Designer\.cs$|ModelSnapshot\.cs$|^\.claude/|^cerebro-obsidian/|^CLAUDE\.md$")


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, env=ENV)
    return r.returncode, r.stdout.strip()


code, top = git("rev-parse", "--show-toplevel")
if code != 0:
    sys.exit("No estoy dentro de un repo git.")
root = Path(top)
os.chdir(root)
vault = root / "cerebro-obsidian"
home = vault / "00 Home.md"

desde = sys.argv[sys.argv.index("--desde") + 1] if "--desde" in sys.argv else None
origen = "argumento --desde"
if not desde:
    text = home.read_text(encoding="utf-8") if home.exists() else ""
    m_commit = re.search(r"[Ss]incronizado (?:hasta|al)(?: el)? commit `([0-9a-f]{7,40})`", text)
    m_fecha = re.search(r"[Ss]incronizado (?:hasta|al)[^\n]*?(\d{4}-\d{2}-\d{2})", text)
    if m_commit:
        desde, origen = m_commit.group(1), "commit en 00 Home.md"
    elif m_fecha:
        desde, origen = m_fecha.group(1), "fecha en 00 Home.md"
    else:
        sys.exit("No encontré la sincronización en 00 Home.md; usa --desde <commit|AAAA-MM-DD>.")

es_fecha = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", desde))
if es_fecha:
    rango = ["--since", f"{desde} 00:00:00", "--branches"]  # incluye el día de sincronización: mejor de más que de menos
else:
    if git("rev-parse", "--verify", "--quiet", f"{desde}^{{commit}}")[0] != 0:
        sys.exit(f"El commit {desde} no existe en este repo.")
    rango = ["--branches", f"^{desde}"]

print(f"# Cambios desde {desde} ({origen})\n")

_, log = git("log", *rango, "--no-merges", "--date=short", "--format=@@%h|%ad|%an|%s", "--name-only")
commits, archivos = [], set()
for line in log.splitlines():
    if line.startswith("@@"):
        commits.append(line[2:].split("|", 3))
    elif line.strip():
        archivos.add(line.strip())

print(f"## Commits ({len(commits)}, sin merges, todas las ramas locales)")
for h, fecha, autor, asunto in commits[:40]:
    print(f"  {h} {fecha} {autor[:18]:18} | {asunto[:110]}")
if len(commits) > 40:
    print(f"  … y {len(commits) - 40} más")

_, st = git("status", "--porcelain=v1", "-uall")
sin_commit = {l[3:].strip('"') for l in st.splitlines()}
es_codigo = lambda f: not IGNORAR.search(f) and re.search(r"\.(cs|cshtml|js|css|json)$", f)
print(f"\n## Sin commitear: {len([f for f in sin_commit if es_codigo(f)])} archivo(s) de código")

notas = defaultdict(set)
for f in sorted(archivos | sin_commit):
    if not es_codigo(f):
        continue
    marca = " (sin commitear)" if f in sin_commit else ""
    m = re.match(r"^Domain/(\w+)\.cs$", f)
    if m:
        nota = vault / "02 Entidades" / f"{m.group(1)}.md"
        notas[f"02 Entidades/{m.group(1)}" + ("" if nota.exists() else "  ← NOTA NUEVA")].add(f + marca)
        continue
    destino = next((n for p, n in ARQUITECTURA if re.search(p, f)), None)
    if destino:
        notas[f"01 Arquitectura/{destino}"].add(f + marca)
        continue
    modulo = next((n for p, n in MODULOS if re.search(p, Path(f).stem)), "__sin__")
    if modulo == "__sin__":  # el nombre del archivo no dice nada: probar con las carpetas
        modulo = next((n for p, n in MODULOS if re.search(p, "/".join(Path(f).parts[:-1]))), "__sin__")
    notas["03 Modulos/" + (modulo or "(sin nota de módulo todavía)") if modulo != "__sin__" else "(no mapeado — decide a mano)"].add(f + marca)

print("\n## Notas del vault a revisar → archivos que las afectan")
if not notas:
    print("  Nada: no hubo cambios de código. No hay que actualizar el vault.")
for nota in sorted(notas):
    print(f"\n  [{nota}]")
    for f in sorted(notas[nota]):
        print(f"    {f}")
print("\nRecuerda: actualiza en 00 Home.md la línea de sincronización con el formato"
      " \"Sincronizado hasta commit `<hash>` (AAAA-MM-DD)\".")
