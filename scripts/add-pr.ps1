# Registra a URL de um PR em `pr_pending` do doc, criando o campo quando ele
# nao existe (o sweep apaga o campo quando todos os PRs mergeiam - editar a
# linha "na mao" depois disso nao fazia nada, sem erro: bug real 2026-12-10).
# Idempotente: URL ja presente em qualquer pr_* nao e' duplicada.
# Uso: add-pr.ps1 -Doc tasks/114129-x.md -Url https://github.com/org/repo/pull/123
param(
    [Parameter(Mandatory)][string]$Doc,
    [Parameter(Mandatory)][string]$Url
)
. (Join-Path $PSScriptRoot 'lib-doc.ps1')

if ($Url -notmatch '^https://github\.com/[^/\s]+/[^/\s]+/pull/\d+$') {
    Write-Host "add-pr: URL invalida (esperado https://github.com/<org>/<repo>/pull/<n>): $Url" -ForegroundColor Red
    exit 1
}
$path = if ([IO.Path]::IsPathRooted($Doc)) { $Doc } else { Join-Path (Get-LibRoot) $Doc }
if (-not (Test-Path $path)) { Write-Host "add-pr: doc nao encontrado: $path" -ForegroundColor Red; exit 1 }

$raw = [IO.File]::ReadAllText($path) -replace "`r`n", "`n"
$parsed = Parse-Frontmatter $raw
if (-not $parsed) { Write-Host "add-pr: doc sem frontmatter: $path" -ForegroundColor Red; exit 1 }
$meta = $parsed.Meta

$known = "$($meta['pr_pending']) $($meta['pr_merged']) $($meta['pr_rejected'])"
if ($known -match [regex]::Escape($Url) + '(\s|$)') {
    Write-Host "add-pr: $Url ja registrado - nada a fazer."
    exit 0
}
# placeholder "-"/em-dash (sem PR ainda) conta como vazio; em-dash por
# codepoint - .ps1 sem BOM e' lido como ANSI no PowerShell 5.1.
$prior = (Clean-Field $meta['pr_pending']) -replace "^[-\s$([char]0x2014)]+`$", ''
$meta['pr_pending'] = ("$prior $Url").Trim()
if ($meta['status'] -eq 'completed') { $meta['status'] = 'in_progress' }
$meta['updated'] = (Get-Date -Format 'yyyy-MM-dd')

$body = $parsed.Body -replace '^\n+', ''
$newText = ((Serialize-Frontmatter $meta) + $body) -replace "`n", "`r`n"
[IO.File]::WriteAllText($path, $newText)
Write-Host "add-pr: $Url registrado em pr_pending ($([IO.Path]::GetFileName($path)))."
