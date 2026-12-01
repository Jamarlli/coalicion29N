"""Une los objetivos-NN.json validados en un catálogo con ids estables y prepara las tareas de viabilidad.

Uso: python -I pipeline/catalogo.py [--par pp-vox] [--tareas 8]

Lee data/pares/<par>/objetivos-NN.json (cada uno se valida contra su lote) y, si existe,
data/pares/<par>/costura.json: objetivos y medidas que unen extractos de lotes distintos.
En la costura, un objetivo con el mismo título que uno de los lotes se funde con él, y
"quitar" lista títulos de medidas de los lotes que la costura sustituye.

Escribe:
- data/pares/<par>/catalogo.json: objetivos (con sus medidas), choques y extractos sin medidas, con ids.
- data/viabilidad/tarea-NN.json (con --tareas N): las medidas comunes y los objetivos comunes, repartidos
  en N tareas por orden temático, para evaluar su viabilidad (ver data/viabilidad/INSTRUCCIONES.md).
"""
import argparse, json, pathlib, re, sys, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'pipeline'))
from validar import validar, plano, lados  # noqa: E402


def slug(s, usados, pref):
    s = unicodedata.normalize('NFD', s.lower().strip('¿?'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    s = pref + ('-'.join(s.split('-')[:8]) or 'x')
    base, k = s, 2
    while s in usados:
        s, k = f'{base}-{k}', k + 1
    usados.add(s)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--par', default='pp-vox')
    ap.add_argument('--tareas', type=int, default=0)
    args = ap.parse_args()
    leer = lambda p: json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
    tax = leer(RAIZ / 'data/fuente/taxonomia.json')
    extractos = leer(RAIZ / 'data/fuente/extractos.json')
    EX = {e['id']: e for e in extractos}
    A, B = args.par.split('-')
    carpeta = RAIZ / 'data/pares' / args.par
    bloque_de = {s['id']: b for b in tax['bloques'] for s in b['subtemas']}
    orden_b = {b['id']: i for i, b in enumerate(tax['bloques'])}

    objetivos, choques, sin, errores = [], [], [], []
    for f in sorted(carpeta.glob('objetivos-*.json')):
        lote = leer(carpeta / f.name.replace('objetivos-', 'lote-'))
        doc = leer(f)
        err = validar(lote, doc)
        if err:
            errores.append(f'{f.name}: {len(err)} errores, p. ej. {err[0]}'); continue
        n = f.stem.split('-')[1]
        for o in doc['objetivos']:
            objetivos.append({**o, 'lote': n})
        choques += [{**c, 'lote': n} for c in doc.get('choques', [])]
        sin += doc.get('sin_medidas', [])
    costura = carpeta / 'costura.json'
    if costura.exists():
        doc = leer(costura)
        quitar = {t.lower() for t in doc.pop('quitar', [])}
        fundir = doc.pop('fundir', [])
        todo = {'par': [A, B], 'bloques': [{'extractos': extractos}]}
        err = validar(todo, doc, cobertura=False)
        tit_m = [m['titulo'].lower() for o in objetivos for m in o['medidas']]
        err += [f'quitar: "{t}" no es el título de ninguna medida' for t in quitar if t not in tit_m]
        err += [f'quitar: "{t}" es el título de varias medidas' for t in quitar if tit_m.count(t) > 1]
        por_t = {o['titulo'].lower(): o for o in objetivos}
        for par in fundir:
            if not (isinstance(par, list) and len(par) == 2 and all(isinstance(t, str) and t.lower() in por_t for t in par)):
                err.append(f'fundir: {par} debe ser ["objetivo que desaparece", "objetivo que lo absorbe"], los dos de los lotes')
        if err:
            errores.append(f'costura.json: {len(err)} errores, p. ej. {err[0]}')
        else:
            for o in objetivos:
                o['medidas'] = [m for m in o['medidas'] if m['titulo'].lower() not in quitar]
            # fundir: el primer objetivo pasa sus medidas, declaraciones y choques al segundo
            for origen, destino in fundir:
                src, dst = por_t[origen.lower()], por_t[destino.lower()]
                dst['medidas'] += src['medidas']
                for l in ('a', 'b'):
                    dst.setdefault('declaran', {}).setdefault(l, [])
                    dst['declaran'][l] += (src.get('declaran') or {}).get(l, [])
                src['medidas'], src['declaran'] = [], {'a': [], 'b': []}
                for c in choques:
                    if c.get('objetivo', '').lower() == origen.lower():
                        c['objetivo'] = dst['titulo']
            objetivos = [o for o in objetivos if o['medidas'] or any((o.get('declaran') or {}).values())]
            por_t = {o['titulo'].lower(): o for o in objetivos}
            for o in doc['objetivos']:
                if o['titulo'].lower() in por_t:
                    dest = por_t[o['titulo'].lower()]
                    dest['medidas'] = [m for m in o['medidas'] if m['quien'] == 'ambos'] + dest['medidas'] + \
                                      [m for m in o['medidas'] if m['quien'] != 'ambos']
                    for l in ('a', 'b'):
                        dest.setdefault('declaran', {}).setdefault(l, [])
                        dest['declaran'][l] += (o.get('declaran') or {}).get(l, [])
                else:
                    objetivos.append({**o, 'lote': 'costura'})
            choques += [{**c, 'lote': 'costura'} for c in doc.get('choques', [])]
            for c in doc.get('choques', []):
                if c.get('objetivo') and c['objetivo'].strip().lower() not in {o['titulo'].lower() for o in objetivos}:
                    errores.append(f'costura.json: el choque «{c["titulo"]}» apunta a un objetivo que no existe: {c["objetivo"]!r}')
            # un extracto que la costura cita deja de estar "sin medidas"
            citados = {c['id'] for o in doc['objetivos'] for m in o['medidas'] for l in 'ab' for c in m.get(l, [])}
            sin = [s for s in sin if s['id'] not in citados]
    if errores:
        print('\n'.join(errores)); sys.exit(1)

    objetivos = [o for o in objetivos if o['medidas'] or any((o.get('declaran') or {}).values())]
    objetivos.sort(key=lambda o: orden_b.get(bloque_de[o['subtema']]['id'], 99))
    uo, um, uc = set(), set(), set()
    cita = lambda c: {'id': c['id'], 'cita': plano(c['cita'])}
    cat = {'par': [A, B], 'objetivos': [], 'choques': [], 'sin_medidas': sin}
    for o in objetivos:
        ls = lados(o)
        estado = 'comun' if ls == {'a', 'b'} else ('solo_a' if ls == {'a'} else 'solo_b')
        meds = sorted(o['medidas'], key=lambda m: {'ambos': 0, 'a': 1, 'b': 2}[m['quien']])
        cat['objetivos'].append({
            'id': slug(o['titulo'], uo, 'o-'), 'titulo': o['titulo'].strip(), 'subtema': o['subtema'],
            'bloque': bloque_de[o['subtema']]['id'], 'estado': estado,
            'comun': any(m['quien'] == 'ambos' for m in meds),
            'declaran': {l: [cita(c) for c in (o.get('declaran') or {}).get(l, [])] for l in ('a', 'b')},
            'medidas': [{'id': slug(m['titulo'], um, 'm-'), 'titulo': m['titulo'].strip(), 'quien': m['quien'],
                         **({'grado': m['grado'], 'matiz': m.get('matiz', '').strip()} if m['quien'] == 'ambos' else {}),
                         'a': [cita(c) for c in m.get('a', [])], 'b': [cita(c) for c in m.get('b', [])]} for m in meds],
        })
    for c in sorted(choques, key=lambda c: orden_b.get(bloque_de[c['subtema']]['id'], 99)):
        cat['choques'].append({'id': slug(c['titulo'], uc, 'x-'), 'titulo': c['titulo'].strip(), 'subtema': c['subtema'],
                               'bloque': bloque_de[c['subtema']]['id'], 'objetivo': c.get('objetivo', ''),
                               'matiz': c['matiz'].strip(), 'a': [cita(x) for x in c['a']], 'b': [cita(x) for x in c['b']]})
    (carpeta / 'catalogo.json').write_text(json.dumps(cat, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    O = cat['objetivos']
    meds = [m for o in O for m in o['medidas']]
    amb = [m for m in meds if m['quien'] == 'ambos']
    print(f'catalogo.json: {len(O)} objetivos ({sum(o["estado"] == "comun" for o in O)} comunes, '
          f'{sum(o["estado"] == "comun" and o["comun"] for o in O)} con medidas comunes; '
          f'{sum(o["estado"] == "solo_a" for o in O)} solo {A}, {sum(o["estado"] == "solo_b" for o in O)} solo {B}), '
          f'{len(meds)} medidas ({len(amb)} comunes: {sum(m["grado"] == "igual" for m in amb)} iguales), '
          f'{len(cat["choques"])} choques, {len(sin)} extractos sin medidas')

    if not args.tareas:
        return
    pag = lambda c: {'pagina': EX[c['id']]['pagina'], 'extracto': c['id'], 'cita': c['cita']}
    nom_b = {b['id']: b['nombre'] for b in tax['bloques']}
    items = []
    for o in O:
        if o['estado'] != 'comun':
            continue
        items.append({'id': o['id'], 'tipo': 'objetivo', 'bloque': nom_b[o['bloque']], 'titulo': o['titulo'],
                      'declaran': {A: [pag(c) for c in o['declaran']['a']], B: [pag(c) for c in o['declaran']['b']]},
                      'medidas_comunes': [m['titulo'] for m in o['medidas'] if m['quien'] == 'ambos'],
                      f'medidas_{A}': [{'titulo': m['titulo'], 'citas': [pag(c) for c in m['a']]} for m in o['medidas'] if m['quien'] == 'a'],
                      f'medidas_{B}': [{'titulo': m['titulo'], 'citas': [pag(c) for c in m['b']]} for m in o['medidas'] if m['quien'] == 'b']})
        for m in o['medidas']:
            if m['quien'] == 'ambos':
                items.append({'id': m['id'], 'tipo': 'medida', 'bloque': nom_b[o['bloque']], 'objetivo': o['titulo'],
                              'titulo': m['titulo'], 'grado': m['grado'], 'matiz': m['matiz'],
                              A: [pag(c) for c in m['a']], B: [pag(c) for c in m['b']]})
    dst = RAIZ / 'data/viabilidad'
    dst.mkdir(parents=True, exist_ok=True)
    for viejo in dst.glob('tarea-*.json'):
        viejo.unlink()
    n = max(1, args.tareas)
    tam = -(-len(items) // n)
    for k in range(n):
        trozo = items[k * tam:(k + 1) * tam]
        if not trozo:
            break
        (dst / f'tarea-{k + 1:02d}.json').write_text(json.dumps(
            {'par': [A, B], 'nota': 'Citas literales de los programas; el texto entero de cada extracto está en data/fuente/extractos.json.',
             'items': trozo}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        bl = sorted({i['bloque'] for i in trozo}, key=lambda x: list(nom_b.values()).index(x))
        print(f'tarea-{k + 1:02d}: {len(trozo)} items ({sum(i["tipo"] == "medida" for i in trozo)} medidas) · {", ".join(bl)}')


if __name__ == '__main__':
    main()
