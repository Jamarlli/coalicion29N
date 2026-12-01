"""Comprueba un fichero de objetivos y medidas contra su lote.

Uso: python -I pipeline/validar.py <lote-NN.json> <objetivos-NN.json> [--sin-cobertura]

Ver data/pares/INSTRUCCIONES.md. Las citas tienen que ser literales del extracto y todos
los extractos del lote tienen que aparecer en alguna cita o en "sin_medidas".
Con --sin-cobertura no se exige cobertura (para costura.json, que une extractos de varios lotes).
"""
import json, pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def plano(s):
    s = re.sub(r'[*_]', '', s)
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


def palabras(s):
    return len(plano(s).split())


def validar(lote, doc, cobertura=True):
    A, B = lote['par']
    textos = {e['id']: (e['partido'], plano(e['texto'])) for b in lote['bloques'] for e in b['extractos']}
    tax = json.loads((RAIZ / 'data/fuente/taxonomia.json').read_text(encoding='utf-8'))
    subtemas = {s['id'] for b in tax['bloques'] for s in b['subtemas']}
    err, citados = [], set()
    extra = set() if cobertura else {'quitar', 'fundir'}  # claves de la costura, que aplica catalogo.py
    if not isinstance(doc, dict) or set(doc) - {'objetivos', 'choques', 'sin_medidas'} - extra:
        return ['el fichero debe ser un objeto con "objetivos", "choques" y "sin_medidas"']

    def citas(q, lista, lado):
        partido = A if lado == 'a' else B
        vistos = set()
        if not isinstance(lista, list):
            err.append(f'{q}: el lado {lado} debe ser una lista'); return
        for c in lista:
            i, cita = c.get('id'), c.get('cita', '')
            if set(c) - {'id', 'cita'}:
                err.append(f'{q}: campos desconocidos en una cita {sorted(set(c) - {"id", "cita"})}')
            if i not in textos:
                err.append(f'{q}: {i} no está en el lote'); continue
            citados.add(i)
            if textos[i][0] != partido:
                err.append(f'{q}: {i} no es de {partido} (lado {lado})')
            if (i, plano(cita)) in vistos:
                err.append(f'{q}: cita repetida en {i}')
            vistos.add((i, plano(cita)))
            n = palabras(cita)
            if not 5 <= n <= 45:
                err.append(f'{q}: la cita de {i} tiene {n} palabras (de 5 a 45)')
            elif plano(cita) not in textos[i][1]:
                err.append(f'{q}: la cita de {i} no es literal: «{plano(cita)[:80]}»')

    def matiz_ok(q, m):
        if palabras(m) > 45:
            err.append(f'{q}: el matiz pasa de 40 palabras')

    tit_obj, tit_med = set(), set()
    for k, o in enumerate(doc.get('objetivos', []), 1):
        q = f'objetivos[{k}] «{o.get("titulo", "")[:50]}»'
        extra = set(o) - {'titulo', 'subtema', 'declaran', 'medidas'}
        if extra:
            err.append(f'{q}: campos desconocidos {sorted(extra)}')
        t = o.get('titulo', '').strip()
        if not 3 <= palabras(t) <= 13:
            err.append(f'{q}: el título del objetivo debe tener de 3 a 12 palabras')
        if t.lower() in tit_obj:
            err.append(f'{q}: objetivo repetido')
        tit_obj.add(t.lower())
        if o.get('subtema') not in subtemas:
            err.append(f'{q}: subtema desconocido {o.get("subtema")!r}')
        dec = o.get('declaran', {}) or {}
        if set(dec) - {'a', 'b'}:
            err.append(f'{q}: "declaran" solo admite "a" y "b"')
        for lado in ('a', 'b'):
            citas(f'{q} declaran', dec.get(lado, []), lado)
        meds = o.get('medidas', [])
        if not meds and not (dec.get('a') or dec.get('b')):
            err.append(f'{q}: un objetivo sin medidas necesita al menos una declaración')
        for j, m in enumerate(meds, 1):
            qm = f'{q} medidas[{j}] «{m.get("titulo", "")[:50]}»'
            extra = set(m) - {'titulo', 'quien', 'grado', 'matiz', 'a', 'b'}
            if extra:
                err.append(f'{qm}: campos desconocidos {sorted(extra)}')
            tm = m.get('titulo', '').strip()
            if not 3 <= palabras(tm) <= 17:
                err.append(f'{qm}: el título de la medida debe tener de 3 a 16 palabras')
            if tm.lower() in tit_med:
                err.append(f'{qm}: medida repetida en el fichero')
            tit_med.add(tm.lower())
            w = m.get('quien')
            if w == 'ambos':
                g, mz = m.get('grado'), m.get('matiz', '').strip()
                if g not in ('igual', 'parecida'):
                    err.append(f'{qm}: una medida de ambos lleva grado "igual" o "parecida"')
                if g == 'parecida' and not mz:
                    err.append(f'{qm}: una medida parecida necesita matiz')
                if g == 'igual' and mz:
                    err.append(f'{qm}: una medida igual va sin matiz')
                matiz_ok(qm, mz)
                for lado in ('a', 'b'):
                    if not m.get(lado):
                        err.append(f'{qm}: falta el lado {lado}')
                    citas(qm, m.get(lado, []), lado)
            elif w in ('a', 'b'):
                otro = 'b' if w == 'a' else 'a'
                if 'grado' in m or m.get('matiz'):
                    err.append(f'{qm}: una medida de un solo partido no lleva grado ni matiz')
                if m.get(otro):
                    err.append(f'{qm}: es de "{w}" pero trae citas del lado {otro}')
                if not m.get(w):
                    err.append(f'{qm}: falta la cita del lado {w}')
                citas(qm, m.get(w, []), w)
            else:
                err.append(f'{qm}: "quien" debe ser "ambos", "a" o "b"')

    for k, c in enumerate(doc.get('choques', []), 1):
        q = f'choques[{k}] «{c.get("titulo", "")[:50]}»'
        extra = set(c) - {'titulo', 'subtema', 'objetivo', 'matiz', 'a', 'b'}
        if extra:
            err.append(f'{q}: campos desconocidos {sorted(extra)}')
        t = c.get('titulo', '').strip()
        if not t.endswith('?') or not 3 <= palabras(t) <= 17:
            err.append(f'{q}: el título de un choque es una pregunta de 3 a 16 palabras')
        if c.get('subtema') not in subtemas:
            err.append(f'{q}: subtema desconocido {c.get("subtema")!r}')
        ob = c.get('objetivo', '')
        if ob and cobertura and ob.strip().lower() not in tit_obj:  # en la costura lo comprueba catalogo.py
            err.append(f'{q}: el objetivo {ob!r} no está en este fichero')
        if not c.get('matiz', '').strip():
            err.append(f'{q}: un choque necesita matiz')
        matiz_ok(q, c.get('matiz', ''))
        for lado in ('a', 'b'):
            if not c.get(lado):
                err.append(f'{q}: falta el lado {lado}')
            citas(q, c.get(lado, []), lado)

    sin = set()
    for s in doc.get('sin_medidas', []):
        i = s.get('id')
        if i not in textos:
            err.append(f'sin_medidas: {i} no está en el lote'); continue
        if not 1 <= palabras(s.get('motivo', '')) <= 12:
            err.append(f'sin_medidas: {i} necesita un motivo de 1 a 12 palabras')
        if i in citados:
            err.append(f'sin_medidas: {i} está citado en una medida; quítalo de sin_medidas')
        sin.add(i)
    if cobertura:
        faltan = sorted(set(textos) - citados - sin)
        if faltan:
            err.append(f'{len(faltan)} extractos no aparecen en ninguna cita ni en sin_medidas: {", ".join(faltan)}')
    return err


def lados(o):
    s = {l for l in ('a', 'b') if (o.get('declaran') or {}).get(l)}
    for m in o.get('medidas', []):
        s |= {'a', 'b'} if m['quien'] == 'ambos' else {m['quien']}
    return s


def resumen(doc):
    obj = doc.get('objetivos', [])
    com = [o for o in obj if lados(o) == {'a', 'b'}]
    con_amb = [o for o in com if any(m['quien'] == 'ambos' for m in o.get('medidas', []))]
    meds = [m for o in obj for m in o.get('medidas', [])]
    amb = [m for m in meds if m['quien'] == 'ambos']
    ig = sum(1 for m in amb if m.get('grado') == 'igual')
    return (f'{len(obj)} objetivos ({len(com)} comunes, {len(con_amb)} de ellos con medidas comunes; '
            f'{sum(1 for o in obj if lados(o) == {"a"})} solo a, {sum(1 for o in obj if lados(o) == {"b"})} solo b), '
            f'{len(meds)} medidas ({len(amb)} de ambos: {ig} iguales y {len(amb) - ig} parecidas), '
            f'{len(doc.get("choques", []))} choques, {len(doc.get("sin_medidas", []))} extractos sin medidas')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    lote = json.loads(pathlib.Path(args[0]).read_text(encoding='utf-8'))
    try:
        doc = json.loads(pathlib.Path(args[1]).read_text(encoding='utf-8'))
    except Exception as e:
        print('JSON inválido:', e); sys.exit(1)
    err = validar(lote, doc, cobertura='--sin-cobertura' not in sys.argv)
    if err:
        print(f'{len(err)} errores'); print('\n'.join(err[:60])); sys.exit(1)
    print('OK:', resumen(doc))
