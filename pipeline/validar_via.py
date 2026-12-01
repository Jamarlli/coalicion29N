"""Comprueba un fichero de viabilidad contra su tarea.

Uso: python -I pipeline/validar_via.py <tarea-NN.json> <via-NN.json>

Ver data/viabilidad/INSTRUCCIONES.md y MARCO.md.
"""
import json, pathlib, re, sys

MAYORIAS = {'gobierno', 'simple', 'absoluta', 'tres_quintos', 'dos_tercios', 'otros', 'no_aplica'}
VEREDICTOS = {'via_libre', 'condiciones', 'dificil', 'bloqueada', 'vaga'}
CONFIANZA = {'alta', 'media', 'baja'}
TIPOS_OBS = {'rango', 'constitucion', 'ue', 'cedh', 'competencias', 'coste', 'tratados', 'practico'}
NIVELES = {'bloquea', 'alto', 'medio', 'bajo'}
TIPOS_FUENTE = {'norma', 'jurisprudencia', 'oficial', 'estudio', 'prensa'}
CAMPOS = {'id', 'via', 'mayoria', 'alcanza', 'veredicto', 'confianza', 'resumen', 'estado', 'obstaculos', 'fuentes'}


def palabras(s):
    return len(re.sub(r'\s+', ' ', s or '').strip().split()) if (s or '').strip() else 0


def validar_eval(e, q):
    err = []
    extra = set(e) - CAMPOS
    if extra:
        err.append(f'{q}: campos desconocidos {sorted(extra)}')
    if palabras(e.get('via', '')) > 32:
        err.append(f'{q}: "via" pasa de 30 palabras')
    if e.get('mayoria') not in MAYORIAS:
        err.append(f'{q}: mayoria debe ser una de {sorted(MAYORIAS)}')
    if not isinstance(e.get('alcanza'), bool):
        err.append(f'{q}: alcanza debe ser true o false')
    if e.get('mayoria') in ('tres_quintos', 'dos_tercios') and e.get('alcanza'):
        err.append(f'{q}: con {e["mayoria"]} PP y Vox no alcanzan: alcanza debe ser false')
    v = e.get('veredicto')
    if v not in VEREDICTOS:
        err.append(f'{q}: veredicto debe ser uno de {sorted(VEREDICTOS)}')
    if e.get('confianza') not in CONFIANZA:
        err.append(f'{q}: confianza debe ser alta, media o baja')
    if not 15 <= palabras(e.get('resumen', '')) <= 52:
        err.append(f'{q}: el resumen debe tener de 15 a 50 palabras (tiene {palabras(e.get("resumen", ""))})')
    if palabras(e.get('estado', '')) > 47:
        err.append(f'{q}: "estado" pasa de 45 palabras')
    fuentes = e.get('fuentes', [])
    ids = set()
    for f in fuentes:
        qf = f'{q} fuente {f.get("id")}'
        if set(f) - {'id', 'titulo', 'url', 'tipo', 'dice'}:
            err.append(f'{qf}: campos desconocidos')
        if not re.fullmatch(r'S\d+', f.get('id', '')):
            err.append(f'{qf}: el id debe ser S1, S2…')
        if f.get('id') in ids:
            err.append(f'{qf}: id repetido')
        ids.add(f.get('id'))
        if not str(f.get('url', '')).startswith('https://'):
            err.append(f'{qf}: la url debe empezar por https://')
        if f.get('tipo') not in TIPOS_FUENTE:
            err.append(f'{qf}: tipo debe ser uno de {sorted(TIPOS_FUENTE)}')
        if not f.get('titulo', '').strip():
            err.append(f'{qf}: falta el título')
        if not 5 <= palabras(f.get('dice', '')) <= 37:
            err.append(f'{qf}: "dice" debe tener de 5 a 35 palabras')
    niveles = []
    for k, o in enumerate(e.get('obstaculos', []), 1):
        qo = f'{q} obstaculos[{k}]'
        if set(o) - {'tipo', 'nivel', 'texto', 'fuentes'}:
            err.append(f'{qo}: campos desconocidos')
        if o.get('tipo') not in TIPOS_OBS:
            err.append(f'{qo}: tipo debe ser uno de {sorted(TIPOS_OBS)}')
        if o.get('nivel') not in NIVELES:
            err.append(f'{qo}: nivel debe ser bloquea, alto, medio o bajo')
        niveles.append(o.get('nivel'))
        if not 10 <= palabras(o.get('texto', '')) <= 72:
            err.append(f'{qo}: el texto debe tener de 10 a 70 palabras')
        fs = o.get('fuentes', [])
        if not fs:
            err.append(f'{qo}: necesita al menos una fuente')
        for s in fs:
            if s not in ids:
                err.append(f'{qo}: la fuente {s} no está en "fuentes"')
    if not fuentes:
        err.append(f'{q}: necesita al menos una fuente')
    orden = ['bloquea', 'alto', 'medio', 'bajo']
    idx = [orden.index(n) for n in niveles if n in orden]
    if idx != sorted(idx):
        err.append(f'{q}: ordena los obstáculos de más a menos grave')
    if v == 'via_libre' and ({'alto', 'bloquea'} & set(niveles)):
        err.append(f'{q}: via_libre no admite obstáculos altos ni bloqueantes')
    if v == 'dificil' and not ({'alto', 'bloquea'} & set(niveles)):
        err.append(f'{q}: dificil necesita al menos un obstáculo alto o bloqueante')
    if v == 'bloqueada' and 'bloquea' not in niveles:
        err.append(f'{q}: bloqueada necesita al menos un obstáculo que bloquee')
    return err


def validar(tarea, doc):
    if not isinstance(doc, dict) or set(doc) != {'evaluaciones'}:
        return ['el fichero debe ser un objeto con "evaluaciones"']
    esperados = [i['id'] for i in tarea['items']]
    vistos = [e.get('id') for e in doc['evaluaciones']]
    err = []
    if sorted(vistos) != sorted(esperados) or len(set(vistos)) != len(vistos):
        faltan = sorted(set(esperados) - set(vistos))
        sobran = sorted(set(vistos) - set(esperados))
        err.append(f'ids: faltan {faltan}, sobran {sobran}')
    for e in doc['evaluaciones']:
        err += validar_eval(e, e.get('id', '?'))
    return err


if __name__ == '__main__':
    tarea = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    try:
        doc = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding='utf-8'))
    except Exception as ex:
        print('JSON inválido:', ex); sys.exit(1)
    err = validar(tarea, doc)
    if err:
        print(f'{len(err)} errores'); print('\n'.join(err[:60])); sys.exit(1)
    from collections import Counter
    c = Counter(e['veredicto'] for e in doc['evaluaciones'])
    nf = sum(len(e['fuentes']) for e in doc['evaluaciones'])
    print(f'OK: {len(doc["evaluaciones"])} evaluaciones · ' + ', '.join(f'{k} {n}' for k, n in c.most_common()) + f' · {nf} fuentes')
