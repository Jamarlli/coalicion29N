"""Genera web/data.js a partir del catálogo de objetivos y medidas y de las evaluaciones de viabilidad.

Uso: python -I pipeline/build_web.py [--par pp-vox]

Lee:
- data/fuente/ (importado de Programas 29N con preparar.py) y data/fuente/escanos.json.
- data/pares/<par>/catalogo.json (lo genera catalogo.py).
- data/viabilidad/via-NN.json, validados contra su tarea-NN.json (ver data/viabilidad/INSTRUCCIONES.md).
"""
import argparse, datetime, html, json, pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'pipeline'))
from validar_via import validar as validar_via  # noqa: E402

SITIO_PROGRAMAS = 'https://programas29n.jamarlli.workers.dev/'


def inline(s):  # igual que en Programas 29N (pipeline/build_web.py)
    s = re.sub(r'\*\* ([,.;:)])', r'**\1', s)
    s = re.sub(r' \*\*([,.;:])\*\*', r'\1', s)
    s = re.sub(r' \*\*([,.;:]) ', r'\1 **', s)
    s = re.sub(r'</?su[pb]>', '', s)
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = s.replace('**', '')
    s = re.sub(r'(?<![\w/])_(?!\s)(.+?)(?<!\s)_(?!\w)', r'<em>\1</em>', s)
    return s


def md_html(texto):
    """Markdown mínimo: párrafos, listas con un nivel de subpuntos, negrita y cursiva (como Programas 29N)."""
    piezas = []
    for bloque in re.split(r'\n\s*\n', texto.strip()):
        for l in bloque.split('\n'):
            if not l.strip():
                continue
            m = re.match(r'^(\s*)[-*]\s+(.*)$', l)
            if m:
                if not piezas or piezas[-1][0] != 'ul':
                    piezas.append(('ul', [], 0))
                items = piezas[-1][1]
                sangria = len(m.group(1))
                if not items:
                    piezas[-1] = ('ul', items, sangria)
                if sangria > piezas[-1][2] and items:
                    items[-1][1].append(m.group(2))
                else:
                    items.append([m.group(2), []])
            else:
                if piezas and piezas[-1][0] == 'p' and piezas[-1][2] is bloque:
                    piezas[-1][1].append(l.strip())
                else:
                    piezas.append(('p', [l.strip()], bloque))
        if piezas and piezas[-1][0] == 'p':
            piezas[-1] = ('p', piezas[-1][1], None)
    out = []
    for pz in piezas:
        if pz[0] == 'p':
            out.append('<p>' + '<br>'.join(inline(x) for x in pz[1]) + '</p>')
        else:
            li = []
            for t, subs in pz[1]:
                sub = ''.join(f'<li>{inline(x)}</li>' for x in subs)
                li.append(f'<li>{inline(t)}' + (f'<ul>{sub}</ul>' if sub else '') + '</li>')
            out.append('<ul>' + ''.join(li) + '</ul>')
    return ''.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--par', default='pp-vox')
    args = ap.parse_args()
    leer = lambda p: json.loads((RAIZ / p).read_text(encoding='utf-8'))
    tax = leer('data/fuente/taxonomia.json')
    partidos = leer('data/fuente/partidos.json')
    origen = leer('data/fuente/origen.json')
    escanos = leer('data/fuente/escanos.json')
    EXT = {e['id']: e for e in leer('data/fuente/extractos.json')}
    A, B = args.par.split('-')
    cat = leer(f'data/pares/{args.par}/catalogo.json')

    # ---- Viabilidad: cada via-NN.json se valida contra su tarea ----
    via, errores = {}, []
    for f in sorted((RAIZ / 'data/viabilidad').glob('via-*.json')):
        tarea = json.loads((f.parent / f.name.replace('via-', 'tarea-')).read_text(encoding='utf-8'))
        doc = json.loads(f.read_text(encoding='utf-8'))
        err = validar_via(tarea, doc)
        if err:
            errores.append(f'{f.name}: {len(err)} errores, p. ej. {err[0]}'); continue
        for e in doc['evaluaciones']:
            via[e['id']] = {
                'via': e['via'], 'may': e['mayoria'], 'al': e['alcanza'], 'ver': e['veredicto'], 'conf': e['confianza'],
                'res': e['resumen'], 'est': e.get('estado', ''),
                'obs': [{'t': o['tipo'], 'n': o['nivel'], 'x': o['texto'], 'f': o['fuentes']} for o in e['obstaculos']],
                'fu': [{'i': s['id'], 't': s['titulo'], 'u': s['url'], 'k': s['tipo'], 'd': s['dice']} for s in e['fuentes']],
            }
    if errores:
        print('\n'.join(errores)); sys.exit(1)

    usados = set()
    cq = lambda cs: [[c['id'], c['cita']] for c in cs]
    objetivos, medidas, choques = [], [], []
    for o in cat['objetivos']:
        objetivos.append({'i': o['id'], 't': o['titulo'], 's': o['subtema'], 'b': o['bloque'], 'e': o['estado'],
                          'c': o['comun'], 'd': {'a': cq(o['declaran']['a']), 'b': cq(o['declaran']['b'])},
                          'm': [m['id'] for m in o['medidas']]})
        usados.update(c['id'] for l in 'ab' for c in o['declaran'][l])
        for m in o['medidas']:
            x = {'i': m['id'], 't': m['titulo'], 'q': m['quien'], 'o': o['id'], 'a': cq(m['a']), 'b': cq(m['b'])}
            if m['quien'] == 'ambos':
                x['g'] = m['grado']
                if m['matiz']:
                    x['z'] = m['matiz']
            medidas.append(x)
            usados.update(c['id'] for l in 'ab' for c in m[l])
    for c in cat['choques']:
        choques.append({'i': c['id'], 't': c['titulo'], 's': c['subtema'], 'k': c['bloque'], 'z': c['matiz'],
                        'o': next((o['id'] for o in cat['objetivos'] if o['titulo'].lower() == c['objetivo'].lower()), ''),
                        'a': cq(c['a']), 'b': cq(c['b'])})
        usados.update(x['id'] for l in 'ab' for x in c[l])

    extractos = {i: {'p': EXT[i]['partido'], 'g': EXT[i]['pagina'], 'h': EXT[i]['titular'], 'c': md_html(EXT[i]['texto'])}
                 for i in sorted(usados)}
    datos = {
        'generado': datetime.date.today().isoformat(),
        'eleccion': 'Elecciones generales, 29 de noviembre de 2026',
        'par': [A, B],
        'origen': {**origen, 'url': SITIO_PROGRAMAS},
        'partidos': partidos,
        'escanos': escanos,
        'bloques': [{'id': b['id'], 'nombre': b['nombre'],
                     'subtemas': [{'id': s['id'], 'nombre': s['nombre']} for s in b['subtemas']]}
                    for b in tax['bloques']],
        'objetivos': objetivos,
        'medidas': medidas,
        'choques': choques,
        'via': via,
        'extractos': extractos,
    }
    js = 'window.COINCIDENCIAS=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';\n'
    (RAIZ / 'web/data.js').write_text(js, encoding='utf-8')
    # Versiona styles.css, data.js y app.js en index.html para que el navegador no sirva copias viejas
    import hashlib
    web = RAIZ / 'web'
    ind = web / 'index.html'
    pag = ind.read_text(encoding='utf-8')
    for f in ('styles.css', 'data.js', 'app.js'):
        v = hashlib.sha1((web / f).read_bytes()).hexdigest()[:8]
        pag = re.sub(rf'"{re.escape(f)}(\?v=[0-9a-f]+)?"', f'"{f}?v={v}"', pag)
    ind.write_text(pag, encoding='utf-8')
    amb = [m for m in medidas if m['q'] == 'ambos']
    sin_via = [m['i'] for m in amb if m['i'] not in via] + [o['i'] for o in objetivos if o['e'] == 'comun' and o['i'] not in via]
    print(f'web/data.js: {len(objetivos)} objetivos, {len(medidas)} medidas ({len(amb)} comunes), {len(choques)} choques, '
          f'{len(via)} evaluaciones de viabilidad, {len(extractos)} extractos, {len(js) // 1024} KB')
    if sin_via:
        print(f'Aviso: {len(sin_via)} medidas u objetivos comunes sin evaluar, p. ej. {sin_via[:3]}')


if __name__ == '__main__':
    main()
