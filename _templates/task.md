---
type: task
status: in_progress
repo: repo-a repo-b
task: TASK_ID
ids: qa=NNNNNN relacionado=NNNNNN
function: O que a task entrega, uma linha
titulo_busca: 3 a 8 palavras-chave do que foi feito
branch: feat/TASK_ID
related:
  - reqs/TASK_ID-slug.md
updated: YYYY-MM-DD
author: Seu Nome
---

# Titulo curto da entrega

<!-- ESTADO da task, lido pelo agente para retomar: no maximo 150 linhas.
Historico (review, tabelas de teste, plano antigo, decisao substituida) vai em
tasks/TASK_ID-slug.historico.md, so' por acrescimo. IDs no frontmatter
(task = card ancora, ids = papeis); PR so' via _ferramenta/scripts/add-pr.ps1
(sem PR, sem linha pr_pending). No texto, citar o papel ("Task QA", "PR do
back"); numero so' como `AZ 118403` / `repo#558`. -->

## Status atual

<!-- Snapshot de 2 a 5 bullets, reescrito a cada toque. Sem PR, URL, hash. -->

## O que falta

<!-- Checklist `- [ ]`. Unico lugar com instrucao que ainda vale (limpeza,
estado deixado no ambiente). Item feito sai NO MESMO PASSO da acao. Com
`- [ ]` aberto o sweep nao fecha a task, mesmo com todos os PRs mergeados. -->

## Decisoes vigentes

<!-- Decisao do PO/dev que restringe o trabalho, com data. Ex.: "2026-12-09 PO:
Sinotica sem comandos". Se mudar, reescrever aqui e mover a antiga para o
historico. -->

## Armadilhas

<!-- O que ja enganou um agente nesta task (branch ja mergeada, simulador
local escondendo falha, env duplicado). Uma linha cada. -->

## Plano

### Entendimento

### Abordagem

### Mudancas por repo

<!-- Divergiu do plano? Uma linha aqui NA HORA (ex.: "removido, nao
escondido"). -->

### Riscos e bloqueios

## Testes unitarios

<!-- Resultado em uma ou duas linhas (o dashboard le esta secao: use ❌ ou
"falhou" se falhar). Tabela completa no historico. -->

## Testes manuais

<!-- Resultado em poucas linhas (o dashboard le: ⏳ ou "pendente" se faltar).
Roteiro e evidencias no historico. -->

## O que foi implementado

<!-- Preencher ao fechar: nomes concretos de campos, endpoints e telas. -->

## REQs seguidas

<!-- Ajustes QA: secao "## Ajustes QA — rodada N" com **Reportado:**,
**Causa raiz:** e **Corrigido:** (o dashboard mostra como card). Review e
deploy: no historico. -->
