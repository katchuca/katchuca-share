# Dev Team Installation v4.0.0 (Multiplataforma + Slice Governor v9.0.0)

Pacote instalador universal para montar uma equipe de 7 especialistas de engenharia governados pelo **Slice Orchestration Governor v9.0.0** (distribuição oficial completa com `self-test-v9.0.0.mjs` `T1`–`T55` e `SHA256SUMS.txt`).

## Pré-requisitos
- **Python 3.10+** (para `scripts/bind_project.py`)
- **Node.js 18+** (para os scripts do `slice-orchestration-governor` v9.0.0 em `.slices/agybot.mjs` e `design-lint.mjs`)
- **Opcional (somente apps desktop):** `npm` para `scripts/install_agent_desktop.py` (`agent-desktop@1.2.0`)

## Instalação Rápida em Qualquer Projeto

```bash
python scripts/bind_project.py \
  --project-name "MeuProjeto" \
  --project-path "/caminho/para/MeuProjeto" \
  --platform all
```

Opções úteis:
- `--platform all|openmausbot|openbot|paperclip|grok-bot|generic`
- `--autonomy AUTONOMY_FIRST|BALANCED|OWNER_GUIDED`
- `--browser-mode CHROME_DEVTOOLS_OR_PLAYWRIGHT|CHROME_DEVTOOLS|PLAYWRIGHT_HEADLESS|MANUAL_ONLY`
- `--tracking-mode auto|GOVERNOR_MANAGED|PROJECT_OWN_DOCS`
- `--force-global-sync` / `--sync-companions` (valida `SHA256SUMS.txt` e sincroniza também `craft-design` e `cinematic-site-components`)
- `--skip-setup` (deixa a configuração interativa `/grill-me` para o primeiro chat no projeto)

### Plataformas Geradas em `<PROJECT_ROOT>/.slices/team-adapters/`
1. **`team_spec.canonical.json`** — Especificação universal neutra.
2. **`openmausbot.propose_team_setup.json`** — Modelo para `propose_team_setup` no OpenMausBot.
3. **`openbot.team_setup.json`** — Modelo para OpenBot.
4. **`paperclip.company_pack.yaml` + `paperclip_agents/*.yaml`** — Pacote de org chart e Execution Policy para Paperclip (`paperclip.ing`).
5. **`grok-bot.team.json` + `generic-agents.md`** — Bundle JSON e Markdown para Grok Bot, OpenClaw e agentes CLI/HTTP genéricos.

## Comandos Principais Pós-Vínculo (dentro do projeto)
```bash
node .slices/agybot.mjs doctor
node .slices/agybot.mjs lifecycle-probe
node .slices/agybot.mjs status
node .slices/agybot.mjs hawd
node .slices/agybot.mjs todo
node .slices/agybot.mjs record --type feat --summary "Resumo da entrega"
node .slices/agybot.mjs design-lint --changed
```

## Vincular e atualizar com segurança

O instalador gera arquivos locais. A criação ou alteração dos bots exige aplicação pela plataforma. Confira os campos e os modelos disponíveis no destino. OpenBot, Paperclip e Grok/OpenClaw recebem modelos de configuração para adaptação. Silhuetas e cores ficam no contrato canônico quando o destino não aceita esses campos.

- **Equipe nova no OpenMausBot** — confirme a disponibilidade de uma instância e um modelo e informe ambos com `--instance-id` e `--model`. Sem esses dois valores o arquivo de criação é um rascunho. Nunca use criação para atualizar.
- **Equipe existente** — obtenha os sete IDs na plataforma e salve um JSON local com as chaves tech_lead, architect, builder, ui_ux, frontend, qa e gate_auditor, cada uma com seu ID. Acrescente `--existing-team mapa.json --platform openmausbot` ao comando. Confira o departamento e o papel de cada ID. Revise `openmausbot.update.json` e aplique uma única vez. Ele acrescenta instruções específicas a cada perfil. Se o bloco 4.0.0 já existe, ignore o perfil atualizado para não duplicar instruções. Preserve personalizações e resolva possíveis conflitos com versões antigas antes de aplicar.
- **Projeto existente** — faça uma cópia de recuperação antes de atualizar. Para manter um checklist próprio no primeiro vínculo use `--tracking-mode PROJECT_OWN_DOCS --checklist tasks/MASTER-CHECKLIST.md`. Configuração anterior só é refeita com `--reconfigure`. Os modelos de projeto são referências. O gerador da v9 cria AGENTS.md com comandos detectados e DESIGN.md em nove seções quando ausentes. Confira os comandos e tokens sugeridos antes do uso.
- **Instalação** — a sincronização global afeta outros projetos vinculados. O instalador oficial rotaciona cópias anteriores. Use `--skip-global-sync` para exigir uma v9 idêntica já instalada. O índice SQLite é local. Use `--no-index` para pular a criação inicial e evite usar recall se a indexação não for permitida. Mantenha documentos privados, índices, IDs e planos gerados fora da distribuição.
- **Verificação** — use `python scripts/test_installation.py` com a v9 global instalada. Os comandos agents-audit, brain-index, recall, context-pack, impasse-check, hygiene-audit e workflow-gen estão documentados em `references/operacao-v9.md` na raiz deste pacote. Os eventos automáticos dependem de suporte do ambiente. A presença do arquivo de configuração não comprova execução.
