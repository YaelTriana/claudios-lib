import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import paquete as pq

RT = "C:\\lib"


def lib(raiz):
    """Biblioteca mínima: un paquete, una skill, un agent."""
    (raiz / "skills/propia/s-a").mkdir(parents=True)
    (raiz / "skills/propia/s-a/SKILL.md").write_text("---\nname: s-a\n---\nA", encoding="utf-8")
    (raiz / "skills/propia/ag").mkdir(parents=True)
    (raiz / "skills/propia/ag/ag.md").write_text("agente", encoding="utf-8")
    (raiz / "skills/propia/s-a/notas.md").write_text("en <proyecto>", encoding="utf-8")
    pl = raiz / "paquetes/demo/plantilla"
    (pl / ".claude").mkdir(parents=True)
    (pl / "CLAUDE.md").write_text("# <proyecto> en <stack>", encoding="utf-8")
    (pl / ".claude/settings.json").write_text('{"x": "<proyecto>"}', encoding="utf-8")
    fichas = [
        {"id": "s-a", "tipo": "skill", "nombre": "s-a", "origen": {"ruta_copia": RT + "\\skills\\propia\\s-a\\SKILL.md"}},
        {"id": "ag", "tipo": "agent", "nombre": "ag", "origen": {"ruta_copia": RT + "\\skills\\propia\\ag\\ag.md"}},
        {"id": "demo", "tipo": "paquete", "nombre": "Demo", "skills": ["s-a"], "agents": ["ag"],
         "placeholders": ["proyecto", "stack"], "origen": {"ruta_copia": RT + "\\paquetes\\demo\\PAQUETE.md"}},
    ]
    (raiz / "index.json").write_text(json.dumps({"raiz": RT, "fichas": fichas}), encoding="utf-8")
    (raiz / "inventario.json").write_text("[]", encoding="utf-8")


VAL = {"proyecto": "Mi App", "stack": "Rust"}


class TestArrancar(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.raiz = Path(self.t.name) / "lib"
        self.raiz.mkdir()
        lib(self.raiz)
        self.dest = Path(self.t.name) / "Mi proyecto nuevo"

    def tearDown(self):
        self.t.cleanup()

    def test_copia_y_reemplaza(self):
        r = pq.arrancar(self.raiz, "demo", self.dest, VAL)
        self.assertEqual((self.dest / "CLAUDE.md").read_text(encoding="utf-8"), "# Mi App en Rust")
        self.assertEqual(json.loads((self.dest / ".claude/settings.json").read_text(encoding="utf-8")), {"x": "Mi App"})
        self.assertTrue((self.dest / ".claude/skills/s-a/SKILL.md").exists())
        self.assertEqual((self.dest / ".claude/skills/s-a/notas.md").read_text(encoding="utf-8"), "en Mi App")
        self.assertEqual((self.dest / ".claude/agents/ag.md").read_text(encoding="utf-8"), "agente")
        self.assertEqual(r["conflictos"], [])
        self.assertEqual(r["omitidos"], [])

    def test_acepta_id_corto(self):
        lib2 = json.loads((self.raiz / "index.json").read_text(encoding="utf-8"))
        lib2["fichas"][2]["id"] = "paquete-demo"
        (self.raiz / "index.json").write_text(json.dumps(lib2), encoding="utf-8")
        (self.raiz / "paquetes/demo").rename(self.raiz / "paquetes/paquete-demo")
        pq.arrancar(self.raiz, "demo", self.dest, VAL)
        self.assertTrue((self.dest / "CLAUDE.md").exists())

    def test_faltan_valores_no_escribe(self):
        with self.assertRaises(pq.FaltanValores) as e:
            pq.arrancar(self.raiz, "demo", self.dest, {"proyecto": "X"})
        self.assertEqual(e.exception.faltan, ["stack"])
        self.assertFalse(self.dest.exists())

    def test_conflicto_no_sobrescribe(self):
        self.dest.mkdir()
        (self.dest / "CLAUDE.md").write_text("mio", encoding="utf-8")
        r = pq.arrancar(self.raiz, "demo", self.dest, VAL)
        self.assertEqual(r["conflictos"], ["CLAUDE.md"])
        self.assertEqual(r["copiados"], [])
        self.assertEqual((self.dest / "CLAUDE.md").read_text(encoding="utf-8"), "mio")
        self.assertFalse((self.dest / ".claude").exists())

    def test_sin_plantilla_falla(self):
        (self.raiz / "paquetes/demo").rename(self.raiz / "paquetes/otro")
        with self.assertRaises(FileNotFoundError):
            pq.arrancar(self.raiz, "demo", self.dest, VAL)
        self.assertFalse(self.dest.exists())

    def test_id_sin_ficha_omitido(self):
        r = pq.arrancar(self.raiz, "demo", self.dest, VAL, extra=["no-existe"])
        self.assertEqual(r["omitidos"], ["no-existe"])

    def test_paquete_inexistente(self):
        with self.assertRaises(KeyError):
            pq.arrancar(self.raiz, "nada", self.dest, VAL)

    def test_cli_conflicto_codigo_2(self):
        self.dest.mkdir()
        (self.dest / "CLAUDE.md").write_text("mio", encoding="utf-8")
        cod = pq.main(["--raiz", str(self.raiz), "arrancar", "demo", str(self.dest), "--valor", "proyecto=Mi App", "--valor", "stack=Rust"])
        self.assertEqual(cod, 2)


OPC = {"push-libre": {"pregunta": "¿Push sin permiso? (si/no)", "permisos": ["Bash(git push:*)"],
                      "texto_si": "push libre", "texto_no": "push con permiso"}}


class TestOpciones(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.raiz = Path(self.t.name) / "lib"
        self.raiz.mkdir()
        lib(self.raiz)
        d = json.loads((self.raiz / "index.json").read_text(encoding="utf-8"))
        d["fichas"][2]["opciones"] = OPC
        (self.raiz / "index.json").write_text(json.dumps(d), encoding="utf-8")
        pl = self.raiz / "paquetes/demo/plantilla"
        (pl / "CLAUDE.md").write_text("Push: <regla-push-libre>", encoding="utf-8")
        (pl / ".claude/settings.json").write_text(json.dumps({"permissions": {"ask": ["Bash(git push:*)"], "allow": []}}), encoding="utf-8")
        self.dest = Path(self.t.name) / "p"

    def tearDown(self):
        self.t.cleanup()

    def perms(self):
        return json.loads((self.dest / ".claude/settings.json").read_text(encoding="utf-8"))["permissions"]

    def test_si_mueve_a_allow(self):
        pq.arrancar(self.raiz, "demo", self.dest, dict(VAL, **{"push-libre": "si"}))
        self.assertEqual(self.perms(), {"ask": [], "allow": ["Bash(git push:*)"]})
        self.assertEqual((self.dest / "CLAUDE.md").read_text(encoding="utf-8"), "Push: push libre")

    def test_no_deja_ask(self):
        pq.arrancar(self.raiz, "demo", self.dest, dict(VAL, **{"push-libre": "no"}))
        self.assertEqual(self.perms(), {"ask": ["Bash(git push:*)"], "allow": []})
        self.assertEqual((self.dest / "CLAUDE.md").read_text(encoding="utf-8"), "Push: push con permiso")

    def test_falta_opcion(self):
        with self.assertRaises(pq.FaltanValores) as e:
            pq.arrancar(self.raiz, "demo", self.dest, VAL)
        self.assertEqual(e.exception.faltan, ["push-libre (si/no)"])

    def test_valor_invalido(self):
        with self.assertRaises(pq.FaltanValores):
            pq.arrancar(self.raiz, "demo", self.dest, dict(VAL, **{"push-libre": "tal vez"}))
        self.assertFalse(self.dest.exists())


class TestCerrar(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.raiz = Path(self.t.name) / "lib"
        self.raiz.mkdir()
        lib(self.raiz)
        self.p = Path(self.t.name) / "proy"
        sk = self.p / ".claude/skills"
        (sk / "s-a").mkdir(parents=True)
        (sk / "s-a/SKILL.md").write_text("---\nname: s-a\n---\nA", encoding="utf-8")
        (sk / "nueva").mkdir()
        (sk / "nueva/SKILL.md").write_text("---\nname: nueva\ndescription: Hace algo nuevo\n---\nN", encoding="utf-8")
        (self.p / ".claude/agents").mkdir()
        (self.p / ".claude/agents/ag.md").write_text("agente cambiado", encoding="utf-8")

    def tearDown(self):
        self.t.cleanup()

    def test_detecta_nueva(self):
        r = pq.cerrar(self.raiz, self.p)
        self.assertEqual(r["nuevas"], ["nueva"])
        self.assertEqual(r["iguales"], ["s-a"])

    def test_modificada_no_sobrescribe(self):
        r = pq.cerrar(self.raiz, self.p, guardar=["ag"])
        self.assertEqual(r["modificadas"], ["ag"])
        self.assertEqual(r["guardadas"], [])
        self.assertEqual((self.raiz / "skills/propia/ag/ag.md").read_text(encoding="utf-8"), "agente")

    def test_guardar_copia_y_respalda_inventario(self):
        r = pq.cerrar(self.raiz, self.p, guardar=["nueva"])
        self.assertEqual(r["guardadas"], ["nueva"])
        self.assertTrue((self.raiz / "skills/propia/nueva/SKILL.md").exists())
        self.assertTrue((self.raiz / "_local/inventario.backup.json").exists())
        self.assertEqual(inv_ruta := json.loads((self.raiz / "inventario.json").read_text(encoding="utf-8"))[0]["ruta_original"], "")
        inv = json.loads((self.raiz / "inventario.json").read_text(encoding="utf-8"))
        self.assertEqual(inv[0]["id"], "nueva")
        self.assertEqual(inv[0]["clase"], "propia")
        self.assertEqual(inv[0]["cuando_usarla"], "Hace algo nuevo")
        self.assertEqual(inv[0]["ruta_copia"], RT + "\\skills\\propia\\nueva\\SKILL.md")


if __name__ == "__main__":
    unittest.main()
