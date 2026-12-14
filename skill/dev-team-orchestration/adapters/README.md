# Adaptadores Multiplataforma (v4.0.0)

Ao executar `scripts/bind_project.py`, os arquivos abaixo são gerados automaticamente dentro de `<PROJECT_ROOT>/.slices/team-adapters/` com as instruções dos 7 especialistas já parametrizadas para o projeto:

- **`team_spec.canonical.json`**: Especificação agnóstica de plataforma (papéis, permissões, cores/ícones, regras v9.0.0).
- **`openmausbot.propose_team_setup.json`**: Modelo para `propose_team_setup` no **OpenMausBot**.
- **`openbot.team_setup.json`**: Modelo para provisionamento de equipe no **OpenBot**.
- **`paperclip.company_pack.yaml`** + **`paperclip_agents/*.yaml`**: Org chart hierárquico (`reportsTo`), `executionPolicy` (Review -> QA/Auditor, Approval -> Humano), `isolatedWorkspaces` e lista de skills para **Paperclip** (`paperclip.ing`).
- **`grok-bot.team.json`** + **`generic-agents.md`**: Definição JSON + guia Markdown para **Grok Bot**, **OpenClaw**, subagentes CLI (`Codex`, `Claude Code`, `Gemini CLI`, `OpenCode`) ou endpoints HTTP/Process customizados.

## Vincular e atualizar com segurança

O instalador gera arquivos locais. A criação ou alteração dos bots exige aplicação pela plataforma. Confira os campos e os modelos disponíveis no destino. OpenBot, Paperclip e Grok/OpenClaw recebem modelos de configuração para adaptação. Silhuetas e cores ficam no contrato canônico quando o destino não aceita esses campos.

- **Equipe nova no OpenMausBot** — confirme a disponibilidade de uma instância e um modelo e informe ambos com `--instance-id` e `--model`. Sem esses dois valores o arquivo de criação é um rascunho. Nunca use criação para atualizar.
- **Equipe existente** — obtenha os sete IDs na plataforma e salve um JSON local com as chaves tech_lead, architect, builder, ui_ux, frontend, qa e gate_auditor, cada uma com seu ID. Acrescente `--existing-team mapa.json --platform openmausbot` ao comando. Confira o departamento e o papel de cada ID. Revise `openmausbot.update.json` e aplique uma única vez. Ele acrescenta instruções específicas a cada perfil. Se o bloco 4.0.0 já existe, ignore o perfil atualizado para não duplicar instruções. Preserve personalizações e resolva possíveis conflitos com versões antigas antes de aplicar.
- **Projeto existente** — faça uma cópia de recuperação antes de atualizar. Para manter um checklist próprio no primeiro vínculo use `--tracking-mode PROJECT_OWN_DOCS --checklist tasks/MASTER-CHECKLIST.md`. Configuração anterior só é refeita com `--reconfigure`. Os modelos de projeto são referências. O gerador da v9 cria AGENTS.md com comandos detectados e DESIGN.md em nove seções quando ausentes. Confira os comandos e tokens sugeridos antes do uso.
- **Instalação** — a sincronização global afeta outros projetos vinculados. O instalador oficial rotaciona cópias anteriores. Use `--skip-global-sync` para exigir uma v9 idêntica já instalada. O índice SQLite é local. Use `--no-index` para pular a criação inicial e evite usar recall se a indexação não for permitida. Mantenha documentos privados, índices, IDs e planos gerados fora da distribuição.
- **Verificação** — use `python scripts/test_installation.py` com a v9 global instalada. Os comandos agents-audit, brain-index, recall, context-pack, impasse-check, hygiene-audit e workflow-gen estão documentados em `references/operacao-v9.md` na raiz deste pacote. Os eventos automáticos dependem de suporte do ambiente. A presença do arquivo de configuração não comprova execução.
