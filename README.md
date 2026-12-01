# Coalición 29N

<https://coalicion29n.jamarlli.workers.dev/>

Qué harán el PP y Vox tras las generales del 29 de noviembre de 2026, en las que suman mayoría absoluta (184 de 350 escaños). La web separa los **objetivos** que comparten de las **medidas** concretas que proponen los dos, y evalúa si cada medida común se puede llevar a cabo: qué mayoría necesita y si choca con la Constitución, con el derecho de la UE, con el Convenio Europeo de Derechos Humanos o con las competencias autonómicas. Todo lleva la cita literal de cada programa y su página.

Parte de [Programas 29N](https://programas29n.jamarlli.workers.dev), que trocea los programas en extractos literales y los clasifica por temas. Esta web toma de ahí los extractos de los dos partidos.

## Qué enseña

- **Qué harán:** las medidas que proponen los dos, con su viabilidad. Es lo más previsible.
- **Qué negociarán:** objetivos que comparten con medidas distintas, y los choques, en los que sus posturas son incompatibles.
- **Por tema:** cada tema con lo que harán, lo que negociarán y, plegado, lo que propone un solo partido.

## Criterios

- **El texto de los partidos es literal.** Cada cita aparece tal cual en su extracto, y `pipeline/validar.py` lo comprueba antes de que entre en la web. Ningún extracto se queda sin revisar: o está citado o figura en `sin_medidas` con un motivo.
- **Objetivo y medida no son lo mismo.** Una medida es de los dos si, aplicándola como la describe uno, se cumple también lo que promete el otro. Si cada uno propone un instrumento distinto, son dos medidas dentro de un objetivo común. Las instrucciones están en [`data/pares/INSTRUCCIONES.md`](data/pares/INSTRUCCIONES.md).
- **La viabilidad cita sus fuentes.** Cada obstáculo remite a una fuente abierta y comprobada, preferentemente primaria (BOE, Tribunal Constitucional, EUR-Lex, TJUE, TEDH, AIReF). El marco común está en [`data/viabilidad/MARCO.md`](data/viabilidad/MARCO.md) y las instrucciones, en [`data/viabilidad/INSTRUCCIONES.md`](data/viabilidad/INSTRUCCIONES.md). Es un análisis orientativo, no un dictamen.
- **Lo que no es del partido se ve.** Los títulos, los matices y el análisis son nuestros y van en letra de palo seco; lo literal va con serifa.
- **No predice.** Que los dos prometan algo no garantiza que se apruebe.

## Pipeline

Todo se ejecuta desde la raíz con `python -I` (Python 3.11, sin dependencias). En Windows, con `PYTHONIOENCODING=utf-8`.

1. `pipeline/preparar.py [--fuente ../programas29N] [--a pp] [--b vox]`: copia en `data/fuente/` los datos de los dos partidos con el commit de Programas 29N del que salen, y reparte los extractos en lotes (`data/pares/<a>-<b>/lote-NN.json`).
2. Un modelo de IA (Claude) lee cada lote siguiendo `data/pares/INSTRUCCIONES.md` y escribe `objetivos-NN.json`: objetivos, medidas, choques y extractos sin medidas.
3. `pipeline/validar.py <lote> <objetivos>`: comprueba estructura, ids, que cada cita sea literal y que todos los extractos estén cubiertos.
4. `data/pares/<a>-<b>/costura.json` (opcional): objetivos y medidas que unen extractos de lotes distintos. Mismo formato, más una lista `quitar` de medidas que sustituye.
5. `pipeline/catalogo.py [--par pp-vox] [--tareas N]`: une los lotes y la costura en `catalogo.json`, con ids estables. Con `--tareas N` reparte las medidas y objetivos comunes en `data/viabilidad/tarea-NN.json`.
6. Un modelo de IA evalúa cada tarea siguiendo `data/viabilidad/INSTRUCCIONES.md` y `MARCO.md`, y escribe `via-NN.json`. Una segunda pasada independiente revisa las fuentes y las afirmaciones.
7. `pipeline/validar_via.py <tarea> <via>`: comprueba campos, escalas, coherencia entre veredicto y obstáculos, y fuentes.
8. `pipeline/build_web.py [--par pp-vox]`: vuelve a validarlo todo y genera `web/data.js`.

Los escaños y los umbrales de mayoría están en `data/fuente/escanos.json`.

## Ver en local y publicar

Abre `web/index.html` en el navegador, o sirve la carpeta:

```sh
python -m http.server -d web
```

Se publica como Programas 29N, con Cloudflare Workers (`wrangler.jsonc` sirve `web/`):

```sh
npx wrangler deploy
```

## Licencias

- **Código:** [MIT](LICENSE).
- **Datos propios** (objetivos, medidas, títulos, matices y análisis de viabilidad): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es).
- **Fuentes tipográficas** (Newsreader y Schibsted Grotesk, en `web/fonts/`): SIL Open Font License 1.1.
- **Los programas electorales son de cada partido.** El texto literal de los extractos no está cubierto por ninguna de las dos licencias.
