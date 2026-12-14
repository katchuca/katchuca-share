# Guia de operação da equipe

Na raiz vinculada, use os comandos abaixo com o prefixo `node .slices/agybot.mjs`. Confira primeiro `doctor` e `lifecycle-probe`. O vínculo local usa o motor global. O código e a pasta administrativa da equipe podem estar separados. Confirme qual revisão está em teste antes de aceitar evidências.

1. O líder verifica classe, critérios e dono de cada arquivo. Em trabalho simples use o menor fluxo com revisão independente. Separe planejamento, implementação e verificação nas mudanças de risco. Use escopos disjuntos para trabalho simultâneo autorizado.
2. Para consultar a memória, use `brain-index` e `recall --query "termo" --limit 3`. Ambos escrevem em SQLite. Em leitura estrita, consulte as fontes originais. O índice cobre apenas os documentos selecionados pelo motor. Leia requisitos externos ao índice diretamente.
3. Use `context-pack --files src/main.py --mode logic --max-chars 6000`, substituindo o arquivo. Os modos spec, logic, security e performance mudam o roteiro da revisão. Confira o diff e dados privados antes de delegar.
4. Para código modificado use `hygiene-audit --changed --json` com base Git válida ou `hygiene-audit --file src/main.py --json`. Confira a cobertura de arquivos. Investigue avisos, faça testes reais e compare com o comportamento esperado. Para UI confira DESIGN.md, DESIGN_TASTE.md, design-lint, teclado e captura em 1280×720 e 390×844. Registre as limitações do ambiente.
5. Diante de repetição, use `impasse-check --transcript caminho.jsonl` apenas com dados autorizados. Mude a estratégia em 55 e interrompa o ciclo em 80. Nunca presuma que os eventos automáticos do Antigravity rodam em outra plataforma.
6. `workflow-gen --kind fanout-review`, `test-fix-loop` e `migration-audit` geram modelos para Antigravity. Revise escopo, modelo e limites antes de usar. Fora dele, execute a sequência equivalente com coordenação local. Nenhum fluxo concede permissões.
7. O líder recebe os resultados do QA e do Auditor com revisão, comando, ambiente e caminho da prova. Bloqueio ou falta de cobertura permanece explícito. Só então atualize o registro canônico do projeto. Use `agents-audit` para detectar instruções extensas. Para monorepos, use `scaffold-constitution --subdir pasta` apenas na pasta autorizada sem regras existentes.

### Referências consultadas em 14/12/2026
- Slice Orchestration Governor 9.0.0, anexo original SHA-256 7ae4b6b45079a13b625e95c1c918e4e5067f153b666ec74faa255db3b2465fa0. Consulte core-engines/slice-orchestration-governor/references/v9-orchestration-and-workflows.md.
- [Google Engineering Practices, revisão de código](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
- [Playwright, testes do comportamento percebido](https://playwright.dev/docs/best-practices)
- [W3C, critérios de acessibilidade](https://www.w3.org/WAI/WCAG22/quickref/)
- [NIST, desenvolvimento seguro](https://csrc.nist.gov/projects/ssdf)
