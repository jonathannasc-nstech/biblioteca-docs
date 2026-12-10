---
name: controle-documentacao
description: >-
  Controle de documentacao na Biblioteca (git em Documentos/Biblioteca), memoria entre
  agentes. Use para task-code, plano de execucao, testes (unitarios+manuais), status,
  handover/handoff ou doc para terceiro (vira PDF em exportacoes/). Task = tasks/{card}-{slug}.md
  (estado, ate 150 linhas) + tasks/{card}-{slug}.historico.md (so acrescimo). NUNCA gravar
  corpo completo em docs/ do repo. Rodar _ferramenta/scripts/sync-all.ps1 por marco.
  NUNCA editar INDEX.md nem catalogo.jsonl.
---

# Controle de documentacao

**Biblioteca:** a raiz deste repo. Leitor principal: o
**agente** que retoma a task. Humano le o dashboard ou um PDF pedido sob demanda. Regras
resumidas em `01-regras-biblioteca.md`.

## Formato: estado + historico (desde 2026-12-10)

Task (card do rastreador ou demanda informal) = dois arquivos em `tasks/`:

| Arquivo | O que guarda | Regra |
|---|---|---|
| `{card}-{slug}.md` (template `_templates/task.md`) | Estado: Status atual, O que falta, Decisoes vigentes, Armadilhas, Plano vigente, resultado dos testes, Ajustes QA, O que foi implementado, REQs | Ate 150 linhas (lint avisa). Reescrito a cada toque |
| `{card}-{slug}.historico.md` (template `_templates/task.historico.md`) | Review, tabelas de teste, rodadas do agente, spec/plano antigo, decisao substituida | Sem frontmatter, so' acrescimo, fato e nao instrucao |

Retomar uma task = ler so' o arquivo de estado. Historico: `grep` pontual quando precisar.

Quando outra skill mandar gravar em `task-code/`, `task-planning/`, `testes/`, `resumo/` ou
`handover-tecnico/`, gravar aqui:

| Pedido da outra skill | Onde |
|---|---|
| task-code (spec) | estado: `## Plano` > `### Entendimento` / `### Abordagem` (curto); spec longa (tabelas, endpoints, criterios tecnicos) no historico, `## Registro` |
| task-planning (plano) | estado: `### Mudancas por repo` / `### Riscos e bloqueios` |
| testes unitarios / manuais / rodada do agente (`qa do agente`) | estado: `## Testes unitarios` / `## Testes manuais` com o resultado em poucas linhas (o dashboard le: `❌`/"falhou", `⏳`/"pendente"); tabela e roteiro no historico, `## Testes` |
| Ajustes QA rodada N | estado: `## Ajustes QA — rodada N` (Reportado / Causa raiz / Corrigido; o dashboard mostra como card) |
| resumo (status, falta, implementado) | estado: `## Status atual` / `## O que falta` / `## O que foi implementado` / `## REQs seguidas` |
| review / deploy | historico: `## Review` > `### Rodada N — data — repo#NNN — veredito` |
| handover / doc para PO, QA, operacao | **nao criar doc**: PDF em `exportacoes/` pela `biblioteca-pdf-export`, a partir do estado da task |
| guia de modulo, contrato, playbook duradouro | portal de documentacao do time, fora da Biblioteca (so' sob pedido) |

`handover-tecnico/`, `task-code/`, `task-planning/`, `testes/` e `resumo/` sao legado: ficam
onde estao (stubs em repos apontam para eles), sem doc novo. `progresso/` tambem saiu do fluxo
(rascunho vira `## Decisoes vigentes`/`### Mudancas por repo`); arquivo de apoio (script,
massa de teste) pode continuar la'. Fora de `tasks/`: `reqs/` (pedido verbatim) e `delegadas/`
(`delegar-task`). `exportacoes/` = saida para humano, sem frontmatter.

## Arquivo de estado — o que vai em cada secao

- `## Status atual`: snapshot de 2 a 5 bullets. Sem PR, URL, hash, run id (lint avisa).
- `## O que falta`: checklist `- [ ]`. **Unico** lugar com instrucao que ainda vale (limpeza,
  estado deixado no ambiente, o que avisar o PO). Item feito sai **no mesmo passo** da acao.
  Com `- [ ]` aberto o sweep nao fecha a task, mesmo com todos os PRs mergeados.
- `## Decisoes vigentes`: decisao do PO/dev que restringe o trabalho, com data. Mudou:
  reescrever aqui e registrar a antiga no historico ("substituida em ...").
- `## Armadilhas`: o que ja enganou um agente nesta task (branch ja mergeada, simulador
  escondendo falha, env errado). Uma linha cada.
- Implementacao divergiu do plano: uma linha em `### Mudancas por repo` **na hora**.
- PO cortou escopo: reler os criterios do `reqs/` na hora e listar em `## O que falta` cada
  criterio afetado (avisar o PO).

## IDs

- `task:` = **card ancora** (REQ, Improvement ou Bug que o PO conhece). Unico ID em comunicacao.
- `ids:` (uma linha) = demais work items por papel: `ids: qa=118458 tc-back=118147 parent=115890`.
- PRs: so' nos campos `pr_pending`/`pr_merged`/`pr_rejected` (URL completa). Registrar PR
  novo **na hora** com o script (cria o campo se nao existir, nao duplica):
  `powershell -ExecutionPolicy Bypass -File _ferramenta/scripts/add-pr.ps1 -Doc tasks/{arquivo}.md -Url <url>`.
  Sem PR: **sem linha `pr_pending`** (nunca `—`).
- No texto, citar o **papel** ("a Task QA", "o PR do back"). Numero indispensavel: `AZ 118403`
  (work item) e `repo#558` (PR). Nunca `#118403` solto (lint avisa).
- Sem `number:`/`pseudo_task:`. Task sem card (`task: general`): `cluster:` com 2-4 palavras.

## Criar ou atualizar

**Atualizar** (o comum): editar so' o que mudou no estado, `updated:` = hoje; o que virou
passado vai para o historico. Task concluida com mais de 150 linhas: separar com
`python -I _ferramenta/scripts/split-task-historico.py [arquivo] --apply` (move Plano, testes
longos e Review sem reescrever texto; sem `--apply` so' simula).

**Criar:**
1. `grep '"task":"{card}"' catalogo.jsonl` (ou `grep -rl "^task: {card}" tasks/ delegadas/`) — ja existe? atualizar.
2. Copiar `_templates/task.md` (frontmatter + corpo); o historico so' quando houver o que guardar.
3. Nada de bloco gerado no corpo (badge, IDs, metadados, "Documentos relacionados"): o sync
   nao injeta mais e remove os antigos.

**Sync por marco** (doc criado, PR aberto, task fechada), nao a cada ajuste:
`powershell -ExecutionPolicy Bypass -File _ferramenta/scripts/sync-all.ps1`. Ler os avisos do
lint e corrigir os do doc tocado.

## Gate — REQ, Task Code e parent antes do plano (bloqueia)

Antes de escrever `## Plano`, `reqs/{card}-{slug}.md` precisa ter, **verbatim**:
1. O card/REQ original. 2. O Task Code (filho do REQ, via MCP do rastreador ou colado pelo usuario),
so' pula se nao existir. 3. O parent (Feature/Epic) em `## Parent`, quando houver.

- No topo do `reqs/`, antes do verbatim: `## Indice` dizendo onde estao (secao e quantidade)
  os criterios de aceite, as regras de negocio e as respostas do PO. HTML do rastreador (ex.: Azure DevOps) convertido
  para Markdown limpo (sem `**` vazio, sem quebra no meio da frase, tabela como tabela);
  texto verbatim. Conversor: `python -I _ferramenta/scripts/azure-html2md.py <json do MCP> <saida.md>`;
  conferir por contagem de palavras que nada sumiu. Exemplo: `reqs/114129-sinotica-pontos-controle.md`.
- Demanda sem card (`task: general`): o pedido original do usuario vai verbatim em `reqs/{slug}.md`.
- Task Code com "Duvidas -> produto": bloqueio em `### Riscos e bloqueios`; nao implementar a parte afetada.
- Artefato de arquivo (relatorio/export): formato vem do REQ/Task Code/parent, nunca inferido.
- **Last check** antes de `status: completed`: reabrir o `reqs/` e conferir item por item.
- Bug: o card ja e' a spec — `reqs/` + `tasks/` (sem spec longa).

## Status

`draft` → `in_progress` → `completed` (`superseded`/`archived` para doc substituido).

| Evento | Acao |
|---|---|
| Plano aprovado / implementacao comecou | `in_progress` |
| Commit + texto/link de PR montado | `add-pr.ps1` na hora (cada PR) |
| Todos os PRs mergeiam | o sweep do sync registra `pr_merged`; fecha a task so' sem `- [ ]` em `O que falta` |
| "Task resolvida?" = sim | last check do Gate; `O que falta` vazio; `completed` |
| "Task resolvida?" = nao | manter `in_progress`; lacuna em `## O que falta` |

INDEX marca "parado ha N dias" doc ativo sem toque ha mais de 14 dias: decidir fechar ou retomar.

## Frontmatter

```yaml
---
type: task                # delegada | rules (legado: task-code, task-planning, testes, resumo, handover-tecnico)
status: in_progress
repo: meu-app-frontend meu-app-backend
task: 118403              # card ancora | general
ids: qa=118458 relacionado=118345
function: Uma linha do que a task entrega
titulo_busca: Balancas de fluxo por terminal   # obrigatorio, 3-8 palavras do que foi FEITO
branch: feat/118403
cluster: Nome do assunto  # so' task: general
related:
  - reqs/118403-balancas-por-terminal.md
updated: YYYY-MM-DD
author: Seu Nome
---
```

`pr_pending`/`pr_merged` entram pelo `add-pr.ps1` e pelo sweep, nao a mao.

## Escrita

Para o agente: frase curta, fato concreto (arquivo, rota, tabela, comando), sem narrativa de
tentativa e erro. Texto para humano (tom, blockquote do REQ, sem jargao) e' trabalho da
`biblioteca-pdf-export` na hora de gerar o PDF.

## Busca

`INDEX.md` = so' as ativas. Historico: `grep` em `catalogo.jsonl` (um doc por linha, todos os
campos do frontmatter), depois abrir o arquivo achado. Nunca ler o catalogo inteiro.

## Repo de projeto

Nunca corpo de doc em `docs/` do repo. So' stub (~5 linhas: titulo + path absoluto na
Biblioteca) quando o YAML tiver `stub:`.

## Commit da Biblioteca

Ao commitar/abrir PR em repo de projeto, `git status` da Biblioteca **inteira**:
- Doc `completed`/`superseded`/`archived`: entra. `draft`/`in_progress` com `updated:` antigo
  e sem doc mais novo da mesma task: perguntar antes.
- `reqs/`, `delegadas/` e `.historico.md`: entram direto. `planos/` e' local (gitignored).
- **Commit e push no mesmo passo** (`git push` logo depois do commit, branch `main`).

Achado fora do assunto atual: commit `docs: sweep de pendencias` separado, antes. Mensagem
simples (`docs: task <card>`), sem commitlint.
