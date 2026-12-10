---
type: rules
status: completed
repo: geral
task: general
function: Regras da Biblioteca
cluster: Regras da Biblioteca
updated: 2026-12-10
author: —
---
# Regras da Biblioteca

Resumo humano. Agentes seguem a versão operacional em
`.claude/skills/controle-documentacao/SKILL.md`.

A Biblioteca é a memória entre agentes: o leitor principal é o agente que retoma a task.
Para pessoa, o dashboard (`_ferramenta/dashboard-visual/dashboard.html`) ou um PDF pedido sob
demanda (`exportacoes/`, skill `biblioteca-pdf-export`).

## Formato (desde 2026-12-10): estado + histórico

| Arquivo | Guarda | Regra |
|---|---|---|
| `tasks/{card}-{slug}.md` | Status atual, O que falta (checklist), Decisões vigentes, Armadilhas, plano vigente, resultado dos testes, Ajustes QA, o que foi implementado | Até 150 linhas, reescrito a cada toque |
| `tasks/{card}-{slug}.historico.md` | Review, tabelas de teste, rodadas, spec e plano antigos, decisão substituída | Sem frontmatter, só acréscimo |

Templates: `_templates/task.md`, `_templates/task.historico.md`, `_templates/delegada.md`.

## Estrutura

```
Biblioteca/
├── INDEX.md                 # ativas (gerado)
├── catalogo.jsonl           # todos os docs, um por linha, para grep (gerado)
├── tasks/                   # estado + histórico por card
├── reqs/                    # pedido/card verbatim, índice de critérios no topo
├── delegadas/               # task de outro dev (aba Time do dashboard)
├── exportacoes/             # PDF/imagem para pessoa (sem frontmatter)
├── progresso/               # só arquivo de apoio (script, massa); fora do fluxo
├── planos/                  # backup local do ExitPlanMode (fora do git)
├── task-code/ task-planning/ testes/ resumo/ handover-tecnico/   # legado, sem doc novo
├── _templates/  _archive/  _ferramenta/
```

Legado fica no lugar: stubs em repos de projeto apontam para `handover-tecnico/`, e a aba
Completas do dashboard lê `resumo/`.

## IDs e PRs

| Onde | O quê |
|---|---|
| `task:` | Card âncora, o work item que o PO conhece. Único ID em comunicação |
| `ids:` | Demais work items por papel: `qa=118458 tc-back=118147 parent=115890` |
| `pr_pending` / `pr_merged` / `pr_rejected` | URLs dos PRs. Registrar com `_ferramenta/scripts/add-pr.ps1`; sem PR, sem linha |

No texto, citar o papel ("a Task QA"). Número indispensável: `AZ 118403` e `repo#558`.

## Status

`draft` → `in_progress` → `completed` | `superseded` | `archived`. O sweep do sync registra os
PRs mergeados e fecha a task só quando não há `- [ ]` em `O que falta`. Ativo sem toque há mais
de 14 dias aparece no INDEX como "parado há N dias".

## Automação

| Script | Função |
|--------|--------|
| `sync-header.ps1` | Normaliza o frontmatter e remove blocos gerados antigos |
| `lint-clusters.ps1` | Cluster divergente (erro); avisos: estado longo, Status atual com PR/URL, `pr_pending` sem URL, `#work-item`, doc em `exportacoes/` |
| `build-index.ps1` | `INDEX.md` + `catalogo.jsonl` |
| `dashboard-visual/scripts/build-dashboard.ps1` | `data.js` do dashboard e sweep de PR |
| `add-pr.ps1` | Registra PR em `pr_pending` (cria o campo, não duplica) |
| `split-task-historico.py` | Separa task concluída longa em estado + histórico, sem reescrever texto |
| `azure-html2md.py` | Converte o HTML de um card do Azure para Markdown limpo (`reqs/`) |
| `sync-all.ps1` | Roda os quatro primeiros em ordem — por marco (doc criado, PR aberto, task fechada) |

Nunca corpo completo de doc em `docs/` de repo de projeto: só stub quando o YAML tiver `stub:`.
