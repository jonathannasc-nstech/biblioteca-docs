# Separa um tasks/{card}-{slug}.md concluido e longo em estado + .historico.md
# (formato desde 2026-12-10), sem reescrever texto: so' move secoes inteiras.
#
# Vai para o historico: "## Plano" e as secoes de spec que vem logo depois dele
# (Contexto tecnico, Tabelas...), secoes de teste com mais de 10 linhas e "## Review".
# Fica no estado: tudo que o dashboard le (Status atual, O que falta, O que foi
# implementado, REQs seguidas, Ajustes QA, testes curtos) e o resto.
# Teste movido deixa uma linha de resultado com a mesma regra do dashboard
# (Get-TestTypeState em build-dashboard.ps1), para a camada nao mudar de cor.
# Link de PR que so' existia no trecho movido fica citado no estado (Get-Signals
# le links do corpo).
#
# Uso: python -I split-task-historico.py [arquivos...] [--apply]
# Sem arquivos: todo tasks/*.md com status completed, mais de 150 linhas e sem
# .historico.md. Sem --apply so' mostra o que faria. Aborta o arquivo se alguma
# palavra do original nao estiver em estado + historico.
import collections, glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
STATE_KEEP = ('Status atual', 'O que falta', 'Decisoes vigentes', 'Armadilhas', 'O que foi implementado', 'REQs seguidas', 'Ajustes QA')
TEST = ('Testes unit', 'Testes manuais', 'Verifica')
MAX_TEST_LINES = 10
PR_RE = r'https?://github\.com/\S*?/pull/\d+'

def words(s):
    return collections.Counter(re.findall(r'\w+', s.lower()))

def demote(text, n):
    return re.sub(r'(?m)^(#{2,6}) ', lambda m: '#' * min(6, len(m.group(1)) + n) + ' ', text)

def test_result(title, text):
    # mesma regra do dashboard: marcador negativo DENTRO da secao
    if title.startswith('Testes manuais'):
        bad = re.search(r'⏳|(?i:pendente)|(?i:não executado)', text)
        return 'pendente' if bad else 'ok'
    bad = re.search(r'❌|(?i:falhou)|(?i:regress\w* encontrada)', text)
    return 'falhou' if bad else 'ok'

def split(path, apply):
    raw = open(path, encoding='utf-8').read()
    crlf = '\r\n' in raw
    t = raw.replace('\r\n', '\n')
    m = re.match(r'(?s)(---\n.*?\n---\n)(.*)', t)
    fm, body = m.group(1), m.group(2)
    h1 = re.search(r'(?m)^# .*$', body)
    pre, rest = body[:h1.end()], body[h1.end():]
    parts = re.split(r'(?m)^(?=## )', rest)
    lead, sections = parts[0], parts[1:]
    rel = os.path.relpath(path, ROOT).replace('\\', '/')
    hist_rel = rel[:-3] + '.historico.md'

    state, review, tests, plano = [], [], [], []
    in_plano = False
    for s in sections:
        title = s.splitlines()[0][3:].strip()
        if title.startswith('Plano'):
            in_plano = True; plano.append(s); continue
        if in_plano and not title.startswith(STATE_KEEP + TEST + ('Review',)):
            plano.append(s); continue
        in_plano = False
        if title.startswith('Review'):
            review.append(s)
        elif title.startswith(TEST) and s.count('\n') > MAX_TEST_LINES:
            res = test_result(title, s)
            tests.append(s)
            state.append(f'## {title}\n\nResultado: {res}. Tabela completa em `{hist_rel}`, `## Testes`.\n\n')
        else:
            state.append(s)

    moved = ''.join(plano + tests + review)
    if not moved:
        return None
    kept = pre + lead + ''.join(state)
    fm_prs = ' '.join(re.findall(r'(?m)^pr_\w+: (.*)$', fm))
    lost = [u for u in dict.fromkeys(re.findall(PR_RE, moved)) if u not in kept and u not in fm_prs]
    note = f'\n\nHistorico (plano, testes detalhados, review): `{hist_rel}`.'
    if lost:
        note += '\n\nPRs citados no historico: ' + ' '.join(lost)
    new_state = fm + pre + note + lead.rstrip('\n') + '\n\n' + ''.join(state).rstrip('\n') + '\n'

    title_line = pre.strip().lstrip('# ').strip()
    hist = [f'# Historico — {title_line}', '',
            f'<!-- Sem frontmatter. Secoes movidas verbatim de {rel} em 2026-12-10 (split-task-historico.py); so\' acrescimo daqui em diante. -->', '']
    if review:
        hist += ['## Review', ''] + [re.sub(r'^## [^\n]*\n', '', s, count=1).strip('\n') + '\n' for s in review]
    if tests:
        hist += ['## Testes', ''] + [demote(s, 1).strip('\n') + '\n' for s in tests]
    if plano:
        hist += ['## Registro', '', '### Plano e spec da implementacao', ''] + [demote(s, 2).strip('\n') + '\n' for s in plano]
    hist_text = '\n'.join(hist).rstrip('\n') + '\n'

    o, n = words(body), words(new_state[len(fm):] + hist_text)
    missing = {w: c - n[w] for w, c in o.items() if n[w] < c}
    info = (rel, t.count('\n'), new_state.count('\n'), hist_text.count('\n'), len(lost), missing)
    if missing or not apply:
        return info
    nl = '\r\n' if crlf else '\n'
    open(path, 'w', encoding='utf-8', newline='').write(new_state.replace('\n', nl))
    open(os.path.join(ROOT, hist_rel), 'w', encoding='utf-8', newline='').write(hist_text.replace('\n', nl))
    return info

def targets():
    for p in sorted(glob.glob(os.path.join(ROOT, 'tasks', '*.md'))):
        if p.endswith('.historico.md') or os.path.exists(p[:-3] + '.historico.md'):
            continue
        t = open(p, encoding='utf-8').read()
        if re.search(r'(?m)^status: completed\s*$', t) and t.count('\n') > 150:
            yield p

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--apply']
    apply = '--apply' in sys.argv
    files = [os.path.abspath(a) for a in args] or list(targets())
    fail = 0
    for f in files:
        r = split(f, apply)
        if not r:
            print(f'sem secao para mover: {f}'); continue
        rel, before, after, hist, lost, missing = r
        status = 'ERRO palavras faltando ' + str(missing) if missing else ('gravado' if apply else 'simulado')
        fail += bool(missing)
        print(f'{rel}: {before} -> {after} linhas (historico {hist}, PRs preservados {lost}) - {status}')
    sys.exit(1 if fail else 0)
