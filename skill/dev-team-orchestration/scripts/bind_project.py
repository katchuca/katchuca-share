#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bind_project.py — Dev Team Installation v4.0.0
Provisionador universal de equipe de 7 especialistas sobre Slice Orchestration Governor v9.0.0.
Suporta OpenMausBot, OpenBot, Paperclip, Grok Bot / OpenClaw e runtimes genéricos.
"""

from pathlib import Path
import tempfile
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROLES_SPEC = [
    {
        "key": "tech_lead",
        "slug": "tech-lead",
        "soul_file": "01_tech_lead_soul.md",
        "role_name": "Tech Lead & Coordenador",
        "title": "Líder de Engenharia (Chief)",
        "paperclip_role": "cto",
        "reports_to": None,
        "chief": True,
        "read_only": False,
        "can_edit_code": False,
        "mascot_body": "star",
        "color": "yellow",
        "capabilities": ["orchestration", "slicing", "risk-routing", "hawd", "tracking"],
    },
    {
        "key": "architect",
        "slug": "architect",
        "soul_file": "02_architect_soul.md",
        "role_name": "Arquiteto de Software",
        "title": "Arquiteto de Sistemas (Spec)",
        "paperclip_role": "architect",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": True,
        "can_edit_code": False,
        "mascot_body": "hexagon",
        "color": "teal",
        "capabilities": ["c4-spec", "contracts", "schemas", "adr"],
    },
    {
        "key": "builder",
        "slug": "builder",
        "soul_file": "03_builder_soul.md",
        "role_name": "Builder (Implementação)",
        "title": "Engenheiro de Código (Builder)",
        "paperclip_role": "engineer",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": False,
        "can_edit_code": True,
        "mascot_body": "squircle",
        "color": "coral",
        "capabilities": ["backend", "red-green", "simplify-pass", "test-integrity"],
    },
    {
        "key": "ui_ux",
        "slug": "ui-ux",
        "soul_file": "04_ui_ux_soul.md",
        "role_name": "UI/UX & Design System",
        "title": "Especialista em Interface & UX",
        "paperclip_role": "designer",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": False,
        "can_edit_code": False,
        "mascot_body": "diamond",
        "color": "green",
        "capabilities": ["design-taste", "anti-pill", "agy-ux-v2", "accessibility"],
    },
    {
        "key": "frontend",
        "slug": "frontend",
        "soul_file": "05_frontend_soul.md",
        "role_name": "Frontend & Componentes",
        "title": "Especialista em Frontend & Interação",
        "paperclip_role": "engineer",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": False,
        "can_edit_code": True,
        "mascot_body": "capsule",
        "color": "blue",
        "capabilities": ["frontend", "ui-states", "motion", "design-lint"],
    },
    {
        "key": "qa",
        "slug": "qa",
        "soul_file": "06_qa_soul.md",
        "role_name": "QA & Validação Real",
        "title": "Engenheiro de QA (QA)",
        "paperclip_role": "qa",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": False,
        "can_edit_code": False,
        "mascot_body": "circle",
        "color": "red",
        "capabilities": ["q-runner", "playwright", "chrome-devtools", "self-repair", "agent-desktop"],
    },
    {
        "key": "gate_auditor",
        "slug": "gate-auditor",
        "soul_file": "07_gate_auditor_soul.md",
        "role_name": "Auditor de Portões (Gate Auditor)",
        "title": "Auditor de Governança & Reviewer",
        "paperclip_role": "reviewer",
        "reports_to": "tech-lead",
        "chief": False,
        "read_only": True,
        "can_edit_code": False,
        "mascot_body": "shield",
        "color": "orange",
        "capabilities": ["read-only-review", "stride-owasp", "handoff-verify", "agy-ux-v2"],
    },
]

PLATFORM_LABELS = {
    "openmausbot": ("OpenMausBot", "coordinate_bots / propose_team_setup"),
    "openbot": ("OpenBot", "coordinate_bots / team_setup"),
    "paperclip": ("Paperclip", "delegação hierárquica (Reports to / Execution Policy)"),
    "grok-bot": ("Grok Bot / OpenClaw", "despacho de subagentes ou roteamento por papel"),
    "generic": ("Agentes Genéricos (CLI / MCP)", "subagentes isolados / pipeline orquestrado"),
}


def norm_posix(p):
    return os.path.abspath(p).replace("\\", "/")


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_text(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def yaml_escape_block(text, indent=2):
    pad = " " * indent
    return "\n".join(pad + line for line in text.rstrip().splitlines())


def run_node(args, cwd):
    node = shutil.which("node")
    if not node:
        return None, "node_not_found"
    res = subprocess.run(
        [node] + args,
        cwd=cwd,
        env={**os.environ, "PYTHONUTF8":"1", "PYTHONIOENCODING":"utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return res, None


def verified(root, manifest):
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "ab9f127d7995187f1ba2100a6dc0b7becf19f83f251e4d197c14f57e868d688b" or not (root / manifest.name).is_file():
        return False
    for line in raw.decode().splitlines():
        digest, rel = line.split(None, 1)
        p = (root / rel.replace(chr(92), "/")).resolve()
        if root.resolve() not in p.parents or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            return False
    return (root / manifest.name).read_bytes() == raw


def checked(cwd, *args):
    result, error = run_node(list(map(str, args)), cwd)
    if error or result.returncode:
        raise SystemExit(error or result.stderr or result.stdout or "Falha em " + str(args[0]))
    return result.stdout


def detect_lifecycle(project_path, requested):
    if requested in ("greenfield", "brownfield"):
        return requested.upper()
    ignore = {".git", ".slices", ".agents", ".agy-vault", ".agy-backups", ".scratch", "node_modules"}
    if not os.path.exists(project_path):
        return "GREENFIELD"
    for entry in os.listdir(project_path):
        if entry in ignore:
            continue
        if entry in ("package.json", "pyproject.toml", "Cargo.toml", "go.mod", "src", "app", "lib"):
            return "BROWNFIELD"
    entries = [e for e in os.listdir(project_path) if e not in ignore]
    return "BROWNFIELD" if entries else "GREENFIELD"


def sync_global_slice_v90(pack_root, args):
    pkg = Path(pack_root) / "core-engines/slice-orchestration-governor"
    target = Path.home() / ".gemini/config/skills" / pkg.name
    manifest = pkg / "SHA256SUMS.txt"
    if not verified(pkg, manifest):
        raise SystemExit("O pacote do Governor diverge da versão original.")
    if not shutil.which("node"):
        raise SystemExit("Node.js ausente.")
    if os.environ.get("AGY_GOVERNOR_GLOBAL_PATH") or os.environ.get("SLICE_GOVERNOR_ROOT"):
        raise SystemExit("Remova substituições de raiz do Governor antes de vincular.")
    if args.force_global_sync and args.skip_global_sync:
        raise SystemExit("Opções de sincronização incompatíveis.")
    if not args.force_global_sync and verified(target, manifest):
        return target
    if args.skip_global_sync:
        raise SystemExit("Motor global ausente ou divergente da v9.0.0.")
    current = target / "VERSION"
    if current.exists() and not args.force_global_sync:
        if tuple(map(int, current.read_text().strip().lstrip("v").split("."))) >= (9,0,0):
            raise SystemExit("Motor divergente ou mais recente preservado. Confira antes de forçar.")
    # T41 e T55 usam o diretório pessoal mesmo se o instalador recebe --home.
    # Forneça um motor real para esses testes antes da primeira instalação.
    home = Path.home()
    with tempfile.TemporaryDirectory(dir=home, prefix=".dt-") as trial:
        seed = Path(trial) / target.relative_to(home)
        for line in manifest.read_text(encoding="utf8").splitlines():
            rel = line.split(None, 1)[1].replace(chr(92), "/")
            (seed/rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pkg/rel, seed/rel)
        shutil.copyfile(manifest, seed/manifest.name)
        if not verified(seed, manifest):
            raise SystemExit("Motor de validação divergente.")
        env = {**os.environ, "USERPROFILE":trial, "HOME":trial,
               "PYTHONUTF8":"1", "PYTHONIOENCODING":"utf-8"}
        result = subprocess.run([shutil.which("node"), seed / "scripts/install.mjs",
                                 "--global-only", "--non-interactive", "--home", home],
                                cwd=seed, env=env)
        if result.returncode:
            raise SystemExit("Falha durante a instalação oficial da v9.")
    if not verified(target, manifest):
        raise SystemExit("Motor instalado não passou na conferência SHA-256.")
    return target


def sync_companion_skills(pack_root):
    home = os.path.expanduser("~")
    skills_root = os.path.join(home, ".gemini", "config", "skills")
    os.makedirs(skills_root, exist_ok=True)
    for skill_name in ("craft-design", "cinematic-site-components"):
        src = os.path.join(pack_root, "core-engines", skill_name)
        dst = os.path.join(skills_root, skill_name)
        if not os.path.exists(src):
            continue
        if os.path.exists(dst):
            print("Habilidade complementar existente preservada:", dst)
            continue

        shutil.copytree(src, dst)
        print(f"[+] Skill complementar sincronizada em: {norm_posix(dst)}")


def ensure_product_constitution_and_docs(pack_root, project_name, project_path, lifecycle):
    tpl_dir = os.path.join(pack_root, "templates", "project-binding")


    if lifecycle == "GREENFIELD":
        for rel in ("docs/SPEC.md", "docs/ARCHITECTURE_C4.md", "docs/ROADMAP.md"):
            dst = os.path.join(project_path, rel.replace("/", os.sep))
            if not os.path.exists(dst):
                content = (
                    read_text(os.path.join(tpl_dir, rel.replace("/", os.sep)))
                    .replace("{{PROJECT_NAME}}", project_name)
                    .replace("{{PROJECT_ROOT}}", norm_posix(project_path))
                )
                write_text(dst, content)
                print(f"[+] Criado documento Greenfield: {rel}")


def bind_v90_project(global_gov, project_path, lifecycle, args):
    root = Path(project_path)
    sl = root / ".slices"
    config = sl / "SLICE_GOVERNOR.json"
    installed = config.exists()
    checked(root, global_gov / "scripts/install.mjs", "--bind-only", "--bind-project",
            root, "--non-interactive", "--enable-qualified-auto")
    def agy(*cmd):
        return checked(root, sl / "agybot.mjs", *cmd)
    def report(*cmd):
        data = json.loads(agy(*cmd))
        if data.get("ok") is False:
            raise SystemExit(f"{cmd[0]} falhou: {data.get('reason', 'confira o diagnóstico')}")
        return data
    rules = "Reutilize a conversa do mesmo lote;Separe implementação, testes e revisão independente;Preserve a interface fora do escopo"
    if not (root/"AGENTS.md").read_text(encoding="utf8").split("<!-- AGYBOT_BOOTSTRAP:START -->")[0].strip():
        agy("scaffold-constitution", "--project", args.project_name, "--rules", rules)
    agents = root / "AGENTS.md"
    # A distribuição oficial v9 conserva um título v8 no bloco gerenciado.
    before, marker, after = agents.read_bytes().partition(b"<!-- AGYBOT_BOOTSTRAP:START -->")
    if marker and b"## Agy Bot v8 " in after.split(b"<!-- AGYBOT_BOOTSTRAP:END -->")[0]:
        agents.write_bytes(before + marker + after.replace(b"## Agy Bot v8 ", b"## Agy Bot v9 ", 1))
    agy("design-md-init", "--project", args.project_name)
    if not args.skip_setup and (not installed or args.reconfigure):
        setup = ["setup", "--autonomy", args.autonomy, "--swarm", "QUALIFIED_AUTO",
                 "--transport", "NATIVE_SUBAGENTS", "--vault-mode", "PROJECT_LOCAL",
                 "--visual", args.visual, "--browser-mode", args.browser_mode]
        if args.tracking_mode != "auto":
            setup.extend(["--tracking-mode", args.tracking_mode])
        if args.checklist:
            setup.extend(["--checklist-path", args.checklist])
        if lifecycle == "GREENFIELD":
            setup.extend(["--canonical-source", "docs/SPEC.md", "--canonical-source-id", "SPEC-PRIMARY"])
        agy(*setup)
        if lifecycle == "GREENFIELD":
            agy("source-register", "--id", "SPEC-PRIMARY", "--ref", "docs/SPEC.md", "--persistence", "LIVING")
    if not (sl/"DESIGN_TASTE.md").exists():
        agy("design-taste-init")
    audit = report("agents-audit")
    print("AGENTS.md:", audit.get("health"), audit.get("warnings", []))
    if args.skip_setup and not installed:
        print("Configuração inicial pendente por solicitação.")
        return
    doc = report("doctor")
    engine = doc.get("pythonEngine", {})
    gov = doc.get("governance", {})
    if not (doc.get("governorVersion") == "9.0.0" and gov.get("onboarded") and gov.get("zeroShadowSafe")
            and gov.get("hooksInstalled") and gov.get("hookSelfCheckPassed")
            and config.exists() and doc.get("ok") and engine.get("available") and len(engine.get("modules", [])) >= 5
            and doc.get("governance", {}).get("hooksKey") == "agybot-v9"):
        raise SystemExit("Diagnóstico incompleto. Confira doctor, Python 3 e o vínculo v9.")
    if args.checklist and json.loads(config.read_text(encoding="utf8"))["tracking"]["checklistPath"] != args.checklist:
        raise SystemExit("Checklist divergente. Confira a configuração existente.")
    if not args.no_index:
        index = report("brain-index")
        print("Índice local:", index.get("engine"), index.get("indexed"))
    print("Governor 9.0.0 verificado.")


def render_roles(pack_root, project_name, project_path, team_name, platform_label, coord_channel):
    roles_dir = os.path.join(pack_root, "roles")
    root_posix = norm_posix(project_path)
    rendered = []
    for spec in ROLES_SPEC:
        raw = read_text(os.path.join(roles_dir, spec["soul_file"]))
        soul = (
            raw.replace("{{PROJECT_NAME}}", project_name)
            .replace("{{PROJECT_ROOT}}", root_posix)
            .replace("{{TEAM_NAME}}", team_name)
            .replace("{{PLATFORM_NAME}}", platform_label)
            .replace("{{COORDINATION_CHANNEL}}", coord_channel)
        )
        rendered.append((spec, soul))
    return rendered


def emit_adapters(pack_root, project_name, project_path, team_name, lifecycle, args):
    adapters_dir = os.path.join(project_path, ".slices", "team-adapters")
    os.makedirs(adapters_dir, exist_ok=True)
    root_posix = norm_posix(project_path)
    selected = (
        ["openmausbot", "openbot", "paperclip", "grok-bot", "generic"]
        if args.platform == "all"
        else [args.platform]
    )

    canonical_roles = render_roles(
        pack_root, project_name, project_path, team_name,
        "Ambiente Agêntico Compatível", "orquestração nativa do ambiente"
    )
    canonical = {
        "v9": {"modes": ["spec", "logic", "performance", "security"], "index": "brain-index", "contextBudget": 6000, "impasse": {"pivot":55, "stop":80}, "workflows":["fanout-review","test-fix-loop","migration-audit"]},
        "schemaVersion": "dev-team-installation/4.0.0",
        "governor": "slice-orchestration-governor@9.0.0",
        "projectName": project_name,
        "projectRoot": root_posix,
        "teamName": team_name,
        "lifecycle": lifecycle,
        "skills": [
            "slice-orchestration-governor",
            "craft-design",
            "cinematic-site-components",
        ],
        "roles": [
            {
                "key": spec["key"],
                "slug": spec["slug"],
                "name": f"{team_name} · {spec['role_name']}",
                "title": spec["title"],
                "isCoordinator": spec["chief"],
                "reportsTo": spec["reports_to"],
                "readOnly": spec["read_only"],
                "canEditCode": spec["can_edit_code"],
                "visual": {"mascotBody": spec["mascot_body"], "color": spec["color"]},
                "capabilities": spec["capabilities"],
                "instructions": soul,
            }
            for spec, soul in canonical_roles
        ],
    }
    write_text(os.path.join(adapters_dir, "team_spec.canonical.json"), json.dumps(canonical, indent=2, ensure_ascii=False) + "\n")

    model_sel = {}
    if args.instance_id:
        model_sel["instanceId"] = args.instance_id
    if args.model:
        model_sel["model"] = args.model
    if not model_sel:
        model_sel = None

    if "openmausbot" in selected and args.existing_team:
        ops = []
        for spec, soul in canonical_roles:
            start = soul.index("## Dev Team 4.0.0")
            ops.append({"action":"update", "botId": args.existing_team[spec["key"]],
                        "fields":{"soulAppend":chr(10)*2 + soul[start:].strip()}})
        payload = {"reason": f"Atualizar {team_name} para Dev Team 4.0.0 e Governor 9.0.0", "operations":ops}
        write_text(os.path.join(adapters_dir, "openmausbot.update.json"), json.dumps(payload, indent=2, ensure_ascii=False) + chr(10))
    elif "openmausbot" in selected:
        if not model_sel or len(model_sel) != 2:
            print("OpenMausBot: modelo e instância pendentes. Complete o plano antes da criação.")
        plat_name, coord = PLATFORM_LABELS["openmausbot"]
        roles = render_roles(pack_root, project_name, project_path, team_name, plat_name, coord)
        ops = []
        for spec, soul in roles:
            fields = {
                "name": f"{team_name} · {spec['role_name']}",
                "title": spec["title"],
                "section": team_name,
                "chiefOfStaff": spec["chief"],
                "cwd": project_path,
                "soul": soul,
            }
            if model_sel and len(model_sel) == 2:
                fields["modelSelection"] = model_sel
            ops.append({"action": "create", "key": spec["key"], "fields": fields})
        payload = {
            "newTeams": [team_name],
            "reason": f"Criar equipe autônoma v4.0.0 (Governor v9.0.0) para {project_name}",
            "operations": ops,
        }
        write_text(os.path.join(adapters_dir, "openmausbot.propose_team_setup.json"), json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    if "openbot" in selected:
        plat_name, coord = PLATFORM_LABELS["openbot"]
        roles = render_roles(pack_root, project_name, project_path, team_name, plat_name, coord)
        openbot_spec = {
            "platform": "openbot",
            "teamName": team_name,
            "projectRoot": root_posix,
            "governorVersion": "9.0.0",
            "bots": [
                {
                    "id": spec["slug"],
                    "name": f"{team_name} · {spec['role_name']}",
                    "title": spec["title"],
                    "department": team_name,
                    "chiefOfStaff": spec["chief"],
                    "mascotBody": spec["mascot_body"],
                    "color": spec["color"],
                    "cwd": root_posix,
                    **({"modelSelection": model_sel} if model_sel else {}),
                    "instructions": soul,
                }
                for spec, soul in roles
            ],
        }
        write_text(os.path.join(adapters_dir, "openbot.team_setup.json"), json.dumps(openbot_spec, indent=2, ensure_ascii=False) + "\n")

    if "paperclip" in selected:
        plat_name, coord = PLATFORM_LABELS["paperclip"]
        roles = render_roles(pack_root, project_name, project_path, team_name, plat_name, coord)
        pc_agents_dir = os.path.join(adapters_dir, "paperclip_agents")
        os.makedirs(pc_agents_dir, exist_ok=True)
        runtime_adapter = args.adapter_runtime or "auto"
        pack_lines = [
            'schemaVersion: "paperclip-team-pack/v1"',
            f'name: {json.dumps(team_name,ensure_ascii=False)}',
            f'projectName: {json.dumps(project_name,ensure_ascii=False)}',
            f'projectRoot: {json.dumps(root_posix,ensure_ascii=False)}',
            'governor: "slice-orchestration-governor@9.0.0"',
            "executionPolicy:",
            "  reviewStage:",
            "    enabled: true",
            '    reviewers: ["qa", "gate-auditor"]',
            "  approvalStage:",
            "    enabled: true",
            '    approver: "human-board"',
            "workspaces:",
            "  isolatedWorktrees: true",
            "agents:",
        ]
        for spec, soul in roles:
            reports_line = f'"{spec["reports_to"]}"' if spec["reports_to"] else "null"
            agent_yaml = "\n".join([
                f'slug: "{spec["slug"]}"',
                f'name: "{spec["role_name"]}"',
                f'title: "{spec["title"]}"',
                f'role: "{spec["paperclip_role"]}"',
                f'department: {json.dumps(team_name,ensure_ascii=False)}',
                f"reportsTo: {reports_line}",
                f'adapter: {json.dumps(runtime_adapter,ensure_ascii=False)}',
                f'cwd: {json.dumps(root_posix,ensure_ascii=False)}',
                f'isolatedWorkspaces: {"true" if spec["can_edit_code"] else "false"}',
                "skills:",
                '  - "slice-orchestration-governor"',
                '  - "craft-design"',
                '  - "cinematic-site-components"',
                "instructions: |",
                yaml_escape_block(soul, indent=2),
                "",
            ])
            write_text(os.path.join(pc_agents_dir, f"{spec['slug']}.yaml"), agent_yaml)
            pack_lines.extend([
                f'  - slug: "{spec["slug"]}"',
                f'    name: "{spec["role_name"]}"',
                f'    role: "{spec["paperclip_role"]}"',
                f"    reportsTo: {reports_line}",
                f'    adapter: {json.dumps(runtime_adapter,ensure_ascii=False)}',
                f'    configFile: "paperclip_agents/{spec["slug"]}.yaml"',
            ])
        write_text(os.path.join(adapters_dir, "paperclip.company_pack.yaml"), "\n".join(pack_lines) + "\n")

    if "grok-bot" in selected:
        plat_name, coord = PLATFORM_LABELS["grok-bot"]
        roles = render_roles(pack_root, project_name, project_path, team_name, plat_name, coord)
        grok_spec = {
            "platform": "grok-bot",
            "teamName": team_name,
            "projectRoot": root_posix,
            "governor": "slice-orchestration-governor@9.0.0",
            "defaultModel": args.model,
            "routing": {
                "coordinator": "tech-lead",
                "classes": {
                    "A": ["builder", "gate-auditor"],
                    "B": ["architect", "builder", "frontend", "qa", "gate-auditor"],
                    "C_D": ["architect", "builder", "ui-ux", "frontend", "qa", "gate-auditor"],
                },
            },
            "agents": [
                {
                    "id": spec["slug"],
                    "name": spec["role_name"],
                    "title": spec["title"],
                    "coordinator": spec["chief"],
                    "readOnly": spec["read_only"],
                    "systemPrompt": soul,
                }
                for spec, soul in roles
            ],
        }
        write_text(os.path.join(adapters_dir, "grok-bot.team.json"), json.dumps(grok_spec, indent=2, ensure_ascii=False) + "\n")

    if "generic" in selected or args.platform == "all":
        plat_name, coord = PLATFORM_LABELS["generic"]
        roles = render_roles(pack_root, project_name, project_path, team_name, plat_name, coord)
        md_parts = [
            f"# {team_name} — Prompts dos Especialistas (v4.0.0 / Governor v9.0.0)\n",
            f"- Projeto: **{project_name}** (`{root_posix}`)",
            f"- Ciclo de vida detectado: `{lifecycle}`\n",
        ]
        for spec, soul in roles:
            md_parts.append(f"---\n\n## {spec['role_name']} (`{spec['slug']}`)\n\n{soul.strip()}\n")
        write_text(os.path.join(adapters_dir, "generic-agents.md"), "\n".join(md_parts))

    return adapters_dir


def main():
    parser = argparse.ArgumentParser(description="Vincula equipe de dev universal v4.0.0 (Slice Governor v9.0.0) a um projeto.")
    parser.add_argument("--project-name", required=True, help="Nome do projeto (ex: MeuProjeto)")
    parser.add_argument("--project-path", required=True, help="Caminho absoluto da raiz do projeto")
    parser.add_argument("--platform", default="all", choices=["all", "openmausbot", "openbot", "paperclip", "grok-bot", "generic"], help="Plataforma alvo dos adaptadores")
    parser.add_argument("--lifecycle", default="auto", choices=["auto", "greenfield", "brownfield"], help="Modo de ciclo de vida")
    parser.add_argument("--team-name", default=None, help="Nome da equipe (padrão: '<PROJECT_NAME> Devs')")
    parser.add_argument("--model", default=None, help="Modelo padrão opcional para os agentes")
    parser.add_argument("--instance-id", default=None, help="ID de instância/provedor opcional (OpenMausBot/OpenBot)")
    parser.add_argument("--adapter-runtime", default="auto", help="Runtime de execução Paperclip (codex, claude_local, opencode, grok, gemini, process, auto)")
    parser.add_argument("--autonomy", default="AUTONOMY_FIRST", choices=["AUTONOMY_FIRST", "BALANCED", "OWNER_GUIDED"], help="Política de autonomia inicial do v9.0.0")
    parser.add_argument("--visual", default="HYBRID", choices=["HUMAN_MANUAL", "HYBRID", "AUTOMATED_FOCUSED"], help="Política de aceitação visual")
    parser.add_argument("--browser-mode", default="CHROME_DEVTOOLS_OR_PLAYWRIGHT", choices=["CHROME_DEVTOOLS_OR_PLAYWRIGHT", "CHROME_DEVTOOLS", "PLAYWRIGHT_HEADLESS", "MANUAL_ONLY"], help="Modo de verificação de navegador")
    parser.add_argument("--tracking-mode", default="auto", choices=["auto", "GOVERNOR_MANAGED", "PROJECT_OWN_DOCS"], help="Modo de tracking (TODO/CHANGELOG/MASTER)")
    parser.add_argument("--skip-setup", action="store_true", help="Pular `agybot setup` automático (deixar onboarding para `/grill-me`)")
    parser.add_argument("--reconfigure", action="store_true", help="Reaplicar `agybot setup` mesmo se já houver SLICE_GOVERNOR.json")
    parser.add_argument("--skip-global-sync", action="store_true", help="Não instalar/atualizar o motor global em ~/.gemini/config/skills/")
    parser.add_argument("--force-global-sync", action="store_true", help="Forçar reinstalação do motor global mesmo se SHA-256 bater")
    parser.add_argument("--sync-companions", action="store_true", help="Sincronizar também craft-design e cinematic-site-components em ~/.gemini/config/skills/")
    parser.add_argument("--checklist", help="Checklist já existente dentro do projeto")
    parser.add_argument("--no-index", action="store_true", help="Não criar índice local de documentos")
    parser.add_argument("--existing-team", help="JSON local de chaves e IDs dos sete bots para atualização no OpenMausBot")
    args = parser.parse_args()
    if args.existing_team:
        ids = json.loads(read_text(args.existing_team))
        if (args.platform not in ("all","openmausbot") or not isinstance(ids, dict)
                or set(ids) != {r["key"] for r in ROLES_SPEC}
                or not all(isinstance(i, str) and i.strip() == i and i for i in ids.values())
                or len(set(ids.values())) != 7):
            parser.error("Use sete IDs únicos e válidos, mapeados por papel, na plataforma OpenMausBot.")
        args.existing_team = ids

    project_path = os.path.abspath(args.project_path)
    os.makedirs(project_path, exist_ok=True)
    team_name = args.team_name or f"{args.project_name} Devs"
    pack_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    lifecycle = detect_lifecycle(project_path, args.lifecycle)
    prior = Path(project_path)/".slices/team-adapters/team_spec.canonical.json"
    if args.lifecycle == "auto" and prior.is_file():
        if not set(os.listdir(project_path)) - {".git",".gitignore",".agents",".slices",".agy-vault",".agy-backups",".scratch","AGENTS.md","DESIGN.md","docs","context","PROJECT_IMPLEMENTATION_MEMORY.md"}:
            if json.loads(read_text(prior)).get("lifecycle") == "GREENFIELD":
                lifecycle = "GREENFIELD"

    print(f"[*] Projeto: {args.project_name} ({norm_posix(project_path)}) | Ciclo: {lifecycle} | Plataforma: {args.platform}")

    if args.checklist:
        checklist = (Path(project_path) / args.checklist).resolve()
        if Path(project_path).resolve() not in checklist.parents or not checklist.is_file():
            parser.error("O checklist precisa existir dentro do projeto.")
        args.checklist = checklist.relative_to(Path(project_path).resolve()).as_posix()
    plan = Path(project_path) / ".slices/team-adapters"
    if args.platform in ("all","openmausbot"):
        opposite = "openmausbot.propose_team_setup.json" if args.existing_team else "openmausbot.update.json"
        if (plan/opposite).exists():
            parser.error("Arquive o plano anterior antes de alternar entre criação e atualização.")
    global_gov = sync_global_slice_v90(pack_root, args)
    if args.sync_companions:
        sync_companion_skills(pack_root)
    ensure_product_constitution_and_docs(pack_root, args.project_name, project_path, lifecycle)
    bind_v90_project(global_gov, project_path, lifecycle, args)

    adapters_dir = emit_adapters(pack_root, args.project_name, project_path, team_name, lifecycle, args)

    print(f"[+] Adaptadores multiplataforma gerados em: {norm_posix(adapters_dir)}")
    print("Dev Team 4.0.0 preparado. A aplicação dos perfis é feita pela plataforma.")


if __name__ == "__main__":
    main()
