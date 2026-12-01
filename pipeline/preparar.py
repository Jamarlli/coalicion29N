"""Importa de Programas 29N lo que hace falta para comparar dos partidos y prepara los lotes.

Uso: python -I pipeline/preparar.py [--fuente ../programas29N] [--a pp] [--b vox] [--palabras 8000]

Escribe:
- data/fuente/: copia recortada de los datos de Programas 29N (solo los dos partidos),
  con el commit del que sale, para que la web se pueda regenerar sin el otro repo.
- data/pares/<a>-<b>/lote-NN.json: los extractos de los dos partidos agrupados por bloque
  temático, para que un modelo empareje sus propuestas (ver INSTRUCCIONES.md).
"""
import argparse, json, pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent

ap = argparse.ArgumentParser()
ap.add_argument('--fuente', default=str(RAIZ.parent / 'programas29N'))
ap.add_argument('--a', default='pp')
ap.add_argument('--b', default='vox')
ap.add_argument('--palabras', type=int, default=8000, help='palabras aproximadas por lote')
args = ap.parse_args()

F = pathlib.Path(args.fuente)
A, B = args.a, args.b
leer = lambda p: json.loads((F / p).read_text(encoding='utf-8'))

try:
    commit = subprocess.run(['git', '-C', str(F), 'rev-parse', '--short', 'HEAD'],
                            capture_output=True, text=True, check=True).stdout.strip()
except Exception:
    commit = ''

tax = leer('data/taxonomia.json')
partidos = [p for p in leer('data/partidos.json') if p['id'] in (A, B)]
if len(partidos) != 2:
    sys.exit(f'No encuentro los dos partidos ({A}, {B}) en data/partidos.json')
clasif = {c['id']: c for c in leer('data/clasificacion.json')}
extractos = [e for e in leer('data/extractos.json') if e['partido'] in (A, B)]

# Metadatos de cada programa (título, fuente, páginas) tal como los publica Programas 29N
meta = {}
data_js = (F / 'web/data.js').read_text(encoding='utf-8')
d = json.loads(data_js[data_js.index('=') + 1:].rstrip().rstrip(';'))
for p in d['partidos']:
    if p['id'] in (A, B):
        meta[p['id']] = {k: p.get(k) for k in ('id', 'corto', 'nombre', 'titulo', 'fuente', 'tipoFuente', 'paginas', 'descarga', 'color')}

marcas = []
for f in sorted((F / 'data/ejes').glob('marcas-*.json')):
    marcas += [m for m in json.loads(f.read_text(encoding='utf-8')) if m['id'].split('-')[0] in (A, B)]

ex_out = []
for e in extractos:
    c = clasif.get(e['id'], {})
    ex_out.append({
        'id': e['id'], 'partido': e['partido'], 'orden': e['orden'], 'tipo': e['tipo'],
        'numero': e.get('numero'), 'ruta': e.get('ruta', []), 'pagina': e.get('pagina'),
        'palabras': e['palabras'], 'texto': e['texto'],
        'subtema': c.get('subtema', ''), 'otros': c.get('otros', []), 'titular': c.get('titular', ''),
    })

dst = RAIZ / 'data/fuente'
dst.mkdir(parents=True, exist_ok=True)
escribir = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
escribir(dst / 'origen.json', {'repo': 'programas29N', 'commit': commit, 'partidos': [A, B]})
escribir(dst / 'taxonomia.json', tax)
escribir(dst / 'partidos.json', [meta[A], meta[B]])
escribir(dst / 'extractos.json', ex_out)
escribir(dst / 'marcas-ejes.json', marcas)

# ---- Lotes: bloques enteros, en el orden de la taxonomía, hasta ~N palabras ----
bloque_de = {s['id']: b['id'] for b in tax['bloques'] for s in b['subtemas']}
por_bloque = {b['id']: [] for b in tax['bloques']}
for e in ex_out:
    por_bloque[bloque_de.get(e['subtema'], 'presentacion')].append(e)

lotes, actual, n = [], [], 0
for b in tax['bloques']:
    xs = por_bloque[b['id']]
    if not xs:
        continue
    w = sum(e['palabras'] for e in xs)
    if actual and n + w > args.palabras:
        lotes.append(actual); actual, n = [], 0
    actual.append(b); n += w
if actual:
    lotes.append(actual)

sub_nombre = {s['id']: s['nombre'] for b in tax['bloques'] for s in b['subtemas']}
par = RAIZ / f'data/pares/{A}-{B}'
par.mkdir(parents=True, exist_ok=True)
for viejo in par.glob('lote-*.json'):
    viejo.unlink()
for i, bs in enumerate(lotes, 1):
    lote = {'par': [A, B], 'bloques': []}
    for b in bs:
        xs = sorted(por_bloque[b['id']], key=lambda e: (e['partido'] != A, e['orden']))
        lote['bloques'].append({
            'id': b['id'], 'nombre': b['nombre'],
            'subtemas': [{'id': s['id'], 'nombre': s['nombre']} for s in b['subtemas']],
            'extractos': [{
                'id': e['id'], 'partido': e['partido'], 'subtema': e['subtema'],
                'subtema_nombre': sub_nombre.get(e['subtema'], ''), 'titular': e['titular'],
                'pagina': e['pagina'], 'texto': e['texto'],
            } for e in xs],
        })
    escribir(par / f'lote-{i:02d}.json', lote)
    w = sum(e['palabras'] for b in bs for e in por_bloque[b['id']])
    na = sum(1 for b in bs for e in por_bloque[b['id']] if e['partido'] == A)
    nb = sum(1 for b in bs for e in por_bloque[b['id']] if e['partido'] == B)
    print(f'lote-{i:02d}: {", ".join(b["id"] for b in bs)} · {A} {na}, {B} {nb} · {w} palabras')
print(f'{len(ex_out)} extractos de {A} y {B} importados de {F.name}@{commit}')
