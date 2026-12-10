# Gera INDEX.md a partir do frontmatter de todos os documentos
param([array]$ParsedDocs)
. (Join-Path $PSScriptRoot 'lib-doc.ps1')
$root = Get-LibRoot
# -ParsedDocs vem de sync-all.ps1 (parse compartilhado); sem ele, parseia
# por conta propria (rodando este script solo) - ver lint-clusters.ps1.
$parsedDocs = if ($ParsedDocs) { $ParsedDocs } else { Get-ParsedDocs $root }
$rows = @()
# Doc ativo sem toque ha mais que isso aparece marcado "parado" no INDEX -
# status manual diverge; o aviso obriga a decidir (fechar ou retomar).
$staleDays = 14
$todayDate = (Get-Date).Date

foreach ($d in $parsedDocs) {
    $f = $d.File
    $p = $d.Parsed
    # `number:` deixou de ser obrigatorio em 2026-11-17 - basta `type:`.
    if (-not $p -or -not $p.Meta['type']) { continue }
    $rel = $f.FullName.Substring($root.Length + 1) -replace '\\', '/'
    $status = Clean-Field $(if ($p.Meta['status']) { $p.Meta['status'] } else { 'draft' })
    $statusLabel = if ($script:StatusLabels.ContainsKey($status)) { $script:StatusLabels[$status] } else { $status }
    $updated = Clean-Field $p.Meta['updated']
    if ($status -in @('draft', 'in_progress') -and $updated -match '^\d{4}-\d{2}-\d{2}$') {
        $age = ($todayDate - [datetime]::ParseExact($updated, 'yyyy-MM-dd', $null)).Days
        if ($age -gt $staleDays) { $statusLabel = "$statusLabel (parado ha $age dias)" }
    }
    $rec = [ordered]@{ path = $rel; type = $p.Meta['type']; status = $status; task = $p.Meta['task'] }
    foreach ($k in @('ids', 'repo', 'titulo_busca', 'function', 'cluster', 'branch', 'pr_pending', 'pr_merged')) {
        if ($p.Meta[$k]) { $rec[$k] = Clean-Field $p.Meta[$k] }
    }
    $rec['updated'] = $updated
    $rows += [PSCustomObject]@{
        Json = ($rec | ConvertTo-Json -Compress)
        Updated = $updated
        Type = $p.Meta['type']
        Status = $status
        Line = "| $(Format-DisplayDate $updated) | [``$rel``]($rel) | $statusLabel | $($p.Meta['repo']) | $($p.Meta['task']) | $($p.Meta['function']) |"
    }
}
$today = Get-Date -Format 'dd/MM/yyyy'

$tableHeader = @(
    '| Atualizado | Arquivo | Status | Repo | Task | Funcao |'
    '|:--|:--|:--|:--|:--|:--|'
)

# INDEX.md fica pequeno de proposito (ativas + cabecalho) - e' o unico arquivo
# que se espera ler por completo. Historico: catalogo.jsonl, um doc por linha
# (grep devolve o registro inteiro numa linha - feito para agente, nao humano).
$index = @(
    '# Indice - Biblioteca'
    ''
    '> **Gerado automaticamente.** Nao editar. Rode ``_ferramenta/scripts/sync-all.ps1`` apos alterar documentos.'
    ''
    "**Pasta:** ``$root``  "
    "**Atualizado:** $today"
    ''
    '---'
    ''
    '## Como usar'
    ''
    '| Acao | Onde |'
    '|:--|:--|'
    '| Regras | [`01-regras-biblioteca.md`](01-regras-biblioteca.md) |'
    '| Task nova (formato atual) | [`_templates/task.md`](_templates/task.md), salvar em `tasks/` |'
    '| Sincronizar tabelas + indice | ``_ferramenta/scripts/sync-all.ps1`` |'
    '| Historico (grep, um doc por linha) | `catalogo.jsonl` |'
    ''
    '---'
    ''
)

$active = $rows | Where-Object { $_.Status -in @('draft', 'in_progress') } | Sort-Object Updated -Descending
if ($active.Count -gt 0) {
    $index += '## Em andamento agora'
    $index += ''
    $index += $tableHeader
    foreach ($r in $active) { $index += $r.Line }
    $index += ''
}

$out = Join-Path $root 'INDEX.md'
[System.IO.File]::WriteAllText($out, ($index -join "`r`n"))

# catalogo.jsonl: todos os docs com frontmatter, mais recente primeiro.
$catOut = Join-Path $root 'catalogo.jsonl'
$jsonl = @($rows | Sort-Object Updated -Descending | ForEach-Object { $_.Json })
[System.IO.File]::WriteAllText($catOut, (($jsonl -join "`n") + "`n"))
Write-Host "build-index: $($rows.Count) entradas"
