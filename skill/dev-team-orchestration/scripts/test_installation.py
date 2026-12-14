"""Teste local de integração. Requer o motor global 9.0.0. Não cria bots."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise SystemExit("Execute sem -O.")
binder = Path(__file__).resolve().with_name("bind_project.py")
def run(root, *argv, fail=False):
    r = subprocess.run(argv, cwd=root, text=True, encoding="utf8", capture_output=True,
                       env={**os.environ, "PYTHONUTF8":"1", "PYTHONIOENCODING":"utf-8"}, timeout=60)
    assert bool(r.returncode) == fail, (r.stdout, r.stderr)
    return r.stdout

def bind(root, *flags, fail=False):
    run(root, sys.executable, binder, "--project-path", root, "--project-name", "Projeto Ágata",
        "--skip-global-sync", *flags, fail=fail)

def data(file):
    return json.loads(file.read_text(encoding="utf8"))

with tempfile.TemporaryDirectory(prefix="devteam-") as tmp:
    new, old = Path(tmp)/"novo projeto", Path(tmp)/"legado"
    new.mkdir()
    old.mkdir()
    bind(new, "--model", "example", "--instance-id", "test")
    sl = new/".slices"
    adapters = sl/"team-adapters"
    canonical = data(adapters/"team_spec.canonical.json")
    roles = canonical["roles"]
    assert len(roles) == len({r["visual"]["mascotBody"] for r in roles}) == 7
    assert canonical["lifecycle"] == "GREENFIELD" and canonical["governor"].endswith("@9.0.0")
    assert "SPEC-PRIMARY" in (sl/"SLICE_GOVERNOR.json").read_text(encoding="utf8")
    design = (new/"DESIGN.md").read_text(encoding="utf8")
    assert len(re.findall(r"^## [1-9]\.",design,re.M)) == 9
    ops = data(adapters/"openmausbot.propose_team_setup.json")["operations"]
    assert len(ops) == 7 and all(op["action"]=="create" and op["fields"]["modelSelection"]["model"]=="example" for op in ops)
    assert len(data(adapters/"openbot.team_setup.json")["bots"]) == 7
    assert len(data(adapters/"grok-bot.team.json")["agents"]) == 7
    assert (adapters/"generic-agents.md").read_text(encoding="utf8").count("## Dev Team 4.0.0") == 7
    assert len(list((adapters/"paperclip_agents").glob("*.yaml"))) == 7
    for file in adapters.rglob("*"):
        if file.is_file():
            text = file.read_text(encoding="utf8")
            assert "{{" not in text and "8.3.0" not in text, file
            if file.suffix == ".yaml":
                try:
                    import yaml
                except ImportError:
                    continue
                assert isinstance(yaml.safe_load(text), dict)
    bind(new)
    assert data(adapters/"team_spec.canonical.json")["lifecycle"]=="GREENFIELD"
    assert (new/"AGENTS.md").read_text(encoding="utf8").count("AGYBOT_BOOTSTRAP:START")==1
    print("PASS projeto novo, repetição, sete perfis e cinco formatos")
    def agy(*args):
        return json.loads(run(new, "node", ".slices/agybot.mjs", *args))
    (new/"docs/test.md").write_text("Conferência projetoagata",encoding="utf8")
    assert agy("brain-index")["indexed"] >= 1
    assert agy("recall","--query","projetoagata")["hits"][0]["file"]=="docs/test.md"
    (new/"code.py").write_text("def somar(a, b):\n    return a + b\n", encoding="utf8")
    for mode in ("logic","spec","performance","security"):
        result=agy("context-pack","--files","code.py","--mode",mode,"--max-chars","6000")
        assert result["fileCount"]==1 and result["mode"]==mode
    assert agy("hygiene-audit","--file","code.py","--json")["filesScanned"]==1
    assert agy("impasse-check")["status"]=="UNKNOWN"
    for kind in ("test-fix-loop","migration-audit","fanout-review"):
        assert "phase(" in run(new,"node",".slices/agybot.mjs","workflow-gen","--kind",kind)
    print("PASS memória, consulta, contexto, higiene, impasse sem dados e três modelos de fluxo")
    (old/"AGENTS.md").write_text("# Regras da equipe\nPreservar este conteúdo do projeto e seu histórico.\n",encoding="utf8")
    (old/"DESIGN.md").write_bytes(b"# Design original\n")
    (old/"lista.md").write_bytes(b"# Lista original\n")
    ids = Path(tmp)/"ids.json"
    ids.write_text("{}", encoding="utf8")
    flags = ("--existing-team",ids,"--platform","openmausbot","--checklist","lista.md","--tracking-mode","PROJECT_OWN_DOCS")
    bind(old,*flags,fail=True)
    assert not (old/".slices").exists()
    ids.write_text(json.dumps({r["key"]:r["slug"] for r in roles}),encoding="utf8")
    bind(old,*flags)
    update=old/".slices/team-adapters/openmausbot.update.json"
    assert not update.with_name("openmausbot.propose_team_setup.json").exists()
    ops=data(update)["operations"]
    assert len(ops)==7 and all(i["action"]=="update" and set(i["fields"])=={"soulAppend"} for i in ops)
    assert (old/"DESIGN.md").read_bytes()==b"# Design original\n"
    assert (old/"lista.md").read_bytes()==b"# Lista original\n"
    assert (old/"AGENTS.md").read_text(encoding="utf8").startswith("# Regras da equipe")
    assert not (old/"docs/SPEC.md").exists()
    print("PASS projeto existente, preservação, atualização por ID e rejeição de mapa inválido")
