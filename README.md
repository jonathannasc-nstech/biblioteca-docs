# 📚 Biblioteca

**A memória de todo o seu trabalho, a um clique — sem abrir repo, sem procurar arquivo.**

![Windows](https://img.shields.io/badge/plataforma-windows-0078D6?logo=windows&logoColor=white)
![Local-first](https://img.shields.io/badge/local--first-100%25-2ea44f)
![Zero deps](https://img.shields.io/badge/depend%C3%AAncias-zero-6b5628)

Estado, plano, testes e histórico de cada task, num dashboard visual gerado a
partir de Markdown puro versionado em Git; quando precisar mandar para alguém, um PDF. Sem banco, sem servidor, sem
build. O agente (Claude Code) escreve os documentos; você navega.

> Telas com dados fictícios, só pra ilustrar.

## O dashboard

Uma página HTML estática, salva nos favoritos do navegador. Três abas
(**Ativas**, **Time**, **Completas**), busca por task/repo/descrição e filtro
por repositório; os dados se atualizam sozinhos a cada sync, sem recarregar.

![Aba Ativas — um card por task, PRs resumidos, camadas e botões de ação](docs/screenshots/dashboard-ativas.png)

- **Um card por task**, mesmo quando ela toca vários repos: PRs resumidos
  numa pílula (aberto/mergeado/fechado, checado via `gh`) e o estado de
  cada camada (migration, back, front, teste unitário, teste manual).
- **Botões de ação** — "Retomar task" e "Reabrir p/ QA" abrem o terminal com
  o comando pronto para o Claude.
- **+ Nova Task** — formulário que abre o Claude já no repo certo, com o
  prompt montado (e o card buscado no Azure DevOps, se o MCP estiver ligado).

![Painel lateral — status, o que falta, implementado, REQs, PRs e documentos](docs/screenshots/dashboard-painel.png)

- **Painel lateral** ao clicar no título: status atual, o que falta, o que
  foi implementado, REQs, PRs, rodadas de QA e links para os documentos.

![Aba Time — tasks delegadas por dev, com PRs e botão de revisar](docs/screenshots/dashboard-time.png)

- **Time** (opcional) — tasks delegadas a outros devs, uma coluna por dev,
  com o estágio de cada uma e o botão "Revisar PR" quando há PR aberto.

![Aba Completas — tabela ordenável com paginação](docs/screenshots/dashboard-completas.png)

- **Completas** — tabela ordenável e paginada, com as visões **Pendências**
  (task encerrada com resumo atrasado) e **Arquivo** (`_archive/`).

## Começando

1. No GitHub, clique em **"Use this template"** (não clone nem dê fork deste
   repo — ele é o starter kit limpo) e clone o repo criado.
2. Abra o Claude Code dentro dele. A skill `biblioteca-setup` pergunta seu
   nome, a pasta dos seus repos e (opcional) um link do Azure DevOps, grava
   `biblioteca.config.json`, instala as skills e hooks globais
   (`install-global.ps1` — pra funcionar de dentro de qualquer repo) e abre
   o dashboard.
3. Opcional: peça *"roda a skill importar-historico-github"* pra povoar o
   dashboard com seus PRs antigos.

> Setup não disparou sozinho? Peça: *"roda a skill biblioteca-setup"*.

No dia a dia, peça ao Claude ("cria a task pra esse card") — a skill
`controle-documentacao` escolhe template, pasta, frontmatter e roda o sync.

## Como funciona

Cada task vira dois arquivos em `tasks/`: o **estado** (`{card}-{slug}.md`, até 150
linhas: status, o que falta, decisões, armadilhas, plano, resultado dos testes) e o
**histórico** (`{card}-{slug}.historico.md`, só acréscimo: review, tabelas de teste,
spec antiga). O agente retoma lendo só o estado. O card original fica verbatim em
`reqs/`. Handover ou doc para outra pessoa não vira doc: vira PDF em `exportacoes/`.
O `sync-all.ps1` lê tudo e regenera `INDEX.md` (ativas), `catalogo.jsonl` (um doc por
linha, para busca) e os dados do dashboard (`dashboard-visual/data.js`):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-all.ps1
```

Tipos, status, nomenclatura e estrutura completa:
[`01-regras-biblioteca.md`](01-regras-biblioteca.md).

### Skills incluídas

| Skill | Papel |
|-------|-------|
| `controle-documentacao` | Gate pra criar/editar qualquer doc (template, status, sync) |
| `biblioteca-setup` | Cadastro guiado na primeira sessão |
| `importar-historico-github` | Gera docs `tasks/` a partir dos seus PRs no GitHub |
| `biblioteca-pdf-export` | PDF no tema do dashboard pra PO/QA/operação — substitui o handover |
| `testes-manuais` | Monta e registra o roteiro de teste manual (API ou tela) no doc da task |
| `mock-completo` | Garante que dado mockado pra teste local cubra o fluxo inteiro da task |
| `delegar-task` | Analisa uma task, passa pra outro dev, acompanha PRs e registra o review (aba **Time**) |
| `evidencia-imagem` | Monta um PNG de evidência (prints + destaques + regras) em `exportacoes/` |
| `task-hub-resume` / `task-hub-qa` | Acionadas pelos botões do dashboard |

Ficam em `.claude/skills/` e `dashboard-visual/.claude/skills/`. As que
fazem sentido fora da Biblioteca (todas menos `biblioteca-setup`,
`importar-historico-github` e `task-hub-*`) também viram globais
(junction em `~/.claude/skills`, feito no setup).

### E o fluxo de desenvolvimento?

A Biblioteca não traz skills de triagem, plano, TDD, review ou git — ela
se pluga em qualquer fluxo. O contrato é a tabela **Gatilhos automáticos**
do `controle-documentacao`: evento do fluxo (plano aprovado, testes
rodados, PR aberto, task fechada) → o que atualizar na Biblioteca. Funciona
com o fluxo do seu `CLAUDE.md`, com um público como o
[superpowers](https://github.com/obra/superpowers), ou sem fluxo nenhum.

A página **Time** é opcional: crie a pasta `delegadas/` (ou deixe a skill
`delegar-task` criar na primeira delegação) pra ela aparecer no header.

## Limitações

- **Só Windows** (scripts `.ps1`).
- **Um usuário, local** — favoritos ficam no `localStorage` do navegador.
- **Cores de PR exigem `gh` autenticado**; sem ele os pills ficam cinza.
- **Opcionais:** Azure DevOps (`azureOrgUrl` no config), protocolo
  `biblioteca-cmd-run:` (`register-protocol.ps1`, sem ele os botões só
  copiam pro clipboard) e MCP `azure-devops` (somente leitura).
