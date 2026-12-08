"""Valida docs/TRACKER.md contra os critérios de rastreabilidade.

Uso: python3 -I .claude/skills/gerar-tracker/scripts/verificar_tracker.py [tracker] [transcricao]
Execute a partir da raiz do repositório.
"""
import glob
import os
import re
import sys

TRACKER = sys.argv[1] if len(sys.argv) > 1 else 'docs/TRACKER.md'
TRANSCRICAO = sys.argv[2] if len(sys.argv) > 2 else 'TRANSCRICAO.md'
COLUNAS = ['ID', 'Documento', 'Tipo', 'Conteúdo (resumo)', 'Fonte', 'Localização']


def ler(caminho):
    with open(caminho, encoding='utf-8') as f:
        return f.read()


def celulas(linha):
    return [c.strip() for c in linha.strip().strip('|').split('|')]


def secao(texto, inicio, fim=None):
    partes = re.split(r'^## ', texto, flags=re.M)
    for p in partes:
        if p.startswith(inicio):
            return p
    return ''


falhas = []
tracker = ler(TRACKER)
falas = set(re.findall(r'^\[(\d\d:\d\d)\] ([A-Za-zÀ-ú]+):', ler(TRANSCRICAO), re.M))

linhas = tracker.splitlines()
try:
    cab = next(i for i, l in enumerate(linhas) if l.startswith('| ID |'))
except StopIteration:
    print('FALHA: cabeçalho da tabela não encontrado')
    sys.exit(1)
if celulas(linhas[cab]) != COLUNAS:
    falhas.append(f'colunas diferentes do formato: {celulas(linhas[cab])}')

rows = []
for l in linhas[cab + 2:]:
    if not l.startswith('|'):
        break
    rows.append(celulas(l))

ids = set()
for r in rows:
    if len(r) != 6:
        falhas.append(f'linha com {len(r)} colunas: {r[:1]}')
        continue
    rid, doc, tipo, conteudo, fonte, local = r
    doc = doc.strip('`')
    local = local.strip('`')
    if rid in ids:
        falhas.append(f'ID repetido: {rid}')
    ids.add(rid)
    if not os.path.exists(doc):
        falhas.append(f'{rid}: documento inexistente {doc}')
    if fonte == 'TRANSCRICAO':
        m = re.fullmatch(r'\[(\d\d:\d\d)\] ([A-Za-zÀ-ú]+)', local)
        if not m:
            falhas.append(f'{rid}: localização fora do formato [hh:mm] Nome: {local}')
        elif (m.group(1), m.group(2)) not in falas:
            falhas.append(f'{rid}: fala inexistente na transcrição: {local}')
    elif fonte == 'CODIGO':
        if not os.path.exists(local):
            falhas.append(f'{rid}: arquivo de código inexistente: {local}')
    else:
        falhas.append(f'{rid}: fonte inválida {fonte}')

total = len(rows)
n_tr = sum(1 for r in rows if len(r) == 6 and r[4] == 'TRANSCRICAO')
n_cod = sum(1 for r in rows if len(r) == 6 and r[4] == 'CODIGO')
pct_tr = 100 * n_tr / total if total else 0
if pct_tr < 70:
    falhas.append(f'apenas {pct_tr:.1f}% das linhas com TRANSCRICAO (mínimo 70%)')
if n_cod < 5:
    falhas.append(f'apenas {n_cod} linhas com CODIGO (mínimo 5)')


def contar(prefixo):
    return sum(1 for i in ids if i.startswith(prefixo))


cobertura = []
docs_rastreados = {r[1].strip('`') for r in rows if len(r) == 6}
if os.path.exists('docs/PRD.md'):
    n = len(re.findall(r'^#### FR-\d+', ler('docs/PRD.md'), re.M))
    cobertura.append(('Requisitos funcionais do PRD', n, contar('PRD-FR-')))
if os.path.exists('docs/RFC.md'):
    rfc = ler('docs/RFC.md')
    n = len(re.findall(r'^### ', secao(rfc, 'Alternativas consideradas'), re.M))
    cobertura.append(('Alternativas do RFC', n, contar('RFC-ALT-')))
    n = len(re.findall(r'^\d+\. ', secao(rfc, 'Questões em aberto'), re.M))
    cobertura.append(('Questões em aberto do RFC', n, contar('RFC-QA-')))
for adr in sorted(glob.glob('docs/adrs/ADR-*.md')):
    cobertura.append((os.path.basename(adr), 1, 1 if adr in docs_rastreados else 0))
if os.path.exists('docs/FDD.md'):
    fdd = ler('docs/FDD.md')
    contratos = secao(fdd, '5.')
    n = len(re.findall(r'^#### ', contratos, re.M))
    cobertura.append(('Endpoints do FDD', n, contar('FDD-CONTRATO-')))
    codigos = set(re.findall(r'`(WEBHOOK_[A-Z_]+)`', secao(fdd, '7.')))
    sem = sorted(c for c in codigos if c not in tracker)
    cobertura.append(('Códigos de erro do FDD (tabela ou nota)', len(codigos), len(codigos) - len(sem)))

for nome, esperado, achado in cobertura:
    if achado < esperado:
        falhas.append(f'cobertura: {nome}: {achado} de {esperado}')

print(f'linhas: {total} | TRANSCRICAO: {n_tr} ({pct_tr:.1f}%) | CODIGO: {n_cod}')
for nome, esperado, achado in cobertura:
    print(f'  {nome}: {achado}/{esperado}')
if falhas:
    print('FALHAS:')
    for f in falhas:
        print(' -', f)
    sys.exit(1)
print('OK: tracker atende os critérios verificáveis')
