#!/usr/bin/env python3
"""Diagnóstico de SOLO LECTURA del repo <proyecto> (carpeta local conectada a Claude).

Uso (desde cualquier carpeta dentro del repo):
    python .claude/skills/git-carpeta-sincronizada/scripts/diagnostico_git.py [--huerfanos] [--reflog RAMA]

Revisa: locks en .git/ (y su antigüedad), rama y HEAD, adelanto/atraso contra el último fetch,
estado del árbol, archivos de tooling de Claude en staging, identidad configurada, stashes y
reflog. Con --huerfanos corre `git fsck --unreachable` (puede tardar) para buscar commits "perdidos".
No escribe nada: usa GIT_OPTIONAL_LOCKS=0 para que ni `git status` toque el índice.
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"}
CLAUDE_TOOLING = re.compile(
    r"^(\.claude/|CLAUDE\.md$|cerebro-obsidian/|Claude outputs/|"
    r"[^/]*(spike|handout|bug-report|reporte|revision|auditoria|plan_implementacion)[^/]*\.md$)",
    re.IGNORECASE,
)


def git(*args, timeout=60):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, env=ENV, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", f"tiempo agotado ({timeout}s)"


def section(title):
    print(f"\n## {title}")


code, top, err = git("rev-parse", "--show-toplevel")
if code != 0:
    sys.exit(f"No estoy dentro de un repo git: {err}")
root = Path(top)
os.chdir(root)
gitdir = Path(git("rev-parse", "--absolute-git-dir")[1])
args = sys.argv[1:]
alerts = []

# 1. Locks
section("Locks en .git/")
locks = sorted(p for p in gitdir.rglob("*.lock") if "objects" not in p.parts)
if not locks:
    print("  Ninguno.")
for p in locks:
    age_min = (time.time() - p.stat().st_mtime) / 60
    print(f"  {p.relative_to(gitdir.parent)}  (modificado hace {age_min:.0f} min)")
    alerts.append(f"Lock presente: {p.name}. Ver 'Problema 1' en la skill (cerrar IDEs; si el shell de Claude no puede borrarlo, pedir permiso de borrado o renombrarlo).")

# 2. Rama y HEAD
section("Rama y HEAD")
branch = git("branch", "--show-current")[1] or "(HEAD separado)"
head = git("log", "-1", "--format=%h %ci %an | %s")[1]
print(f"  Rama: {branch}")
print(f"  HEAD: {head}")
up_code, upstream, _ = git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
fetch_head = gitdir / "FETCH_HEAD"
last_fetch = time.strftime("%Y-%m-%d %H:%M", time.localtime(fetch_head.stat().st_mtime)) if fetch_head.exists() else "nunca"
if up_code == 0:
    counts = git("rev-list", "--left-right", "--count", f"HEAD...{upstream}")[1].split()
    print(f"  Upstream: {upstream} | adelante {counts[0]}, atrás {counts[1]} (según el último fetch: {last_fetch})")
else:
    print(f"  Sin upstream configurado (último fetch: {last_fetch}).")
ok_master, _, _ = git("rev-parse", "--verify", "--quiet", "<rama-principal>")[0:3]
if ok_master == 0 and branch not in ("<rama-principal>", "(HEAD separado)"):
    base = git("merge-base", "HEAD", "<rama-principal>")[1][:7]
    behind_master = git("rev-list", "--count", "HEAD..<rama-principal>")[1]
    print(f"  Base con <rama-principal> local: {base} | <rama-principal> tiene {behind_master} commit(s) que esta rama no")

# 3. Estado
section("Estado del árbol")
porcelain = git("status", "--porcelain=v1", "-uall")[1].splitlines()
staged = [l[3:] for l in porcelain if l[0] not in " ?!"]
modified = [l[3:] for l in porcelain if l[1] in "MD" and l[0] != "?"]
untracked = [l[3:] for l in porcelain if l.startswith("??")]
print(f"  En staging: {len(staged)} | modificados sin stage: {len(modified)} | sin seguimiento: {len(untracked)}")
for f in staged[:15]:
    print(f"    staged: {f}")
tooling = [f for f in staged if CLAUDE_TOOLING.search(f.strip('"'))]
if tooling:
    alerts.append("Hay tooling/documentos de Claude en staging (regla 3): " + ", ".join(tooling[:5]))

# 4. Identidad (solo lectura)
section("Identidad configurada (solo lectura; no la cambies sin permiso)")
for scope in ("--local", "--global"):
    name = git("config", scope, "user.name")[1] or "-"
    mail = git("config", scope, "user.email")[1] or "-"
    print(f"  {scope[2:]}: {name} <{mail}>")

# 5. Stashes
section("Stashes")
stashes = git("stash", "list", "--format=%gd | %cr | %gs")[1].splitlines()
print(f"  {len(stashes)} stash(es)" + (":" if stashes else "."))
for s in stashes[:5]:
    print(f"    {s}")

# 6. Reflog
rama_reflog = args[args.index("--reflog") + 1] if "--reflog" in args and args.index("--reflog") + 1 < len(args) else "HEAD"
section(f"Reflog de {rama_reflog} (últimos 8)")
code, out, err = git("reflog", "show", "-n", "8", "--format=%h %gd %cr | %gs", rama_reflog)
print("\n".join(f"  {l}" for l in out.splitlines()) if code == 0 else f"  {err}")

# 7. Huérfanos (opcional)
if "--huerfanos" in args:
    section("Commits huérfanos (git fsck --unreachable --no-reflog)")
    code, out, err = git("fsck", "--unreachable", "--no-reflog", "--no-progress", timeout=170)
    commits = [l.split()[2] for l in out.splitlines() if l.startswith("unreachable commit")]
    if code not in (0,) and not commits:
        print(f"  fsck falló: {err[:200]}")
    print(f"  {len(commits)} commit(s) inalcanzable(s).")
    rows = []
    for h in commits:
        rows.append(git("log", "-1", "--format=%ci %h %an | %s", h)[1])
    for r in sorted(rows, reverse=True)[:15]:
        print(f"    {r}")
    if commits:
        print("  Para inspeccionar uno: git show --stat <hash>  |  ¿en <rama-principal>?: git merge-base --is-ancestor <hash> <rama-principal>")
else:
    print("\n(Commits huérfanos no revisados; agrega --huerfanos si algo parece perdido.)")

section("Alertas")
print("\n".join(f"  ⚠ {a}" for a in alerts) if alerts else "  Ninguna.")
sys.exit(1 if alerts else 0)
