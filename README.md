<div align="center">

<img src="docs/media/icono.png" width="88" alt="Coalición 29N">

# Coalición 29N

**Qué harán PP y Vox tras el 29N, según sus programas.**<br>
Las medidas que proponen los dos, si se pueden aprobar, y dónde chocan.

[Abrir la web](https://coalicion29n.jamarlli.workers.dev) · [Qué enseña](#-qué-enseña) · [Cómo funciona](#-cómo-funciona) · [Viabilidad](#️-viabilidad) · [Límites](#-límites) · [Primera parte: Programas 29N](https://github.com/Jamarlli/programas29N)

![escaños](https://img.shields.io/badge/escaños-184%20de%20350-9DB2D6)
![medidas comunes](https://img.shields.io/badge/medidas%20comunes-108-9DB2D6)
![evaluaciones](https://img.shields.io/badge/evaluaciones%20de%20viabilidad-217-C4B5E8)
[![código](https://img.shields.io/badge/código-MIT-E6DCC4)](LICENSE)
[![datos](https://img.shields.io/badge/datos-CC%20BY%204.0-E6DCC4)](https://creativecommons.org/licenses/by/4.0/deed.es)

</div>

<p align="center">
  <a href="https://coalicion29n.jamarlli.workers.dev"><img src="docs/media/demo.gif" width="760" alt="Demo: las medidas con vía libre, la viabilidad de una medida, los choques entre PP y Vox, el tema Vivienda y una búsqueda"></a><br>
  <sub>▶️ <a href="docs/media/demo.mp4">Ver la demo en vídeo</a> (25 s)</sub>
</p>

---

> ⚖️ **Análisis orientativo, no un dictamen.** Las citas de los partidos son literales. Los títulos, los matices y el análisis de viabilidad son nuestros, citan sus fuentes y pueden equivocarse. Que los dos prometan algo no garantiza que se apruebe.

## ✨ Qué enseña

PP y Vox suman **184 de 350 escaños**: pueden aprobar leyes y leyes orgánicas, pero no llegan a los 210 que hacen falta para reformar la Constitución o elegir el Tribunal Constitucional y el CGPJ.

| | Sección | Qué hay |
|---|---|---|
| ✅ | **Qué harán** | Las **108 medidas** que proponen los dos, con su viabilidad: 23 con vía libre, 79 con condiciones y 6 difíciles. Es lo más previsible. |
| 🤝 | **Qué negociarán** | **39 objetivos** que comparten con medidas distintas (se sabe adónde quieren ir, pero no cómo) y **6 choques**, en los que sus posturas son incompatibles. |
| 🗂️ | **Por tema** | Cada tema con lo que harán, lo que negociarán y, plegado, lo que propone un solo partido. |

<p align="center">
  <img src="docs/media/choques.png" width="760" alt="Un choque: «¿Mantener la descarbonización como objetivo o acabar con las imposiciones climáticas?», con la cita del PP y la de Vox">
</p>

## 🧭 Cómo funciona

**📄 extractos de Programas 29N** → **🔗 objetivos y medidas comunes** → **⚖️ viabilidad con fuentes** → **🌐 web**

1. Se toman de [Programas 29N](https://github.com/Jamarlli/programas29N) los extractos literales de PP y Vox, con su página.
2. Un modelo de IA (Claude) los lee por lotes y separa **objetivos** («bajar la carga fiscal») de **medidas** concretas («bajar el IRPF»). Una medida es de los dos si, aplicándola como la describe uno, se cumple también lo que promete el otro.
3. Un script comprueba que cada cita aparece tal cual en su extracto y que ningún extracto se queda sin revisar: o está citado o figura como «sin medidas» con un motivo.
4. Para cada medida y objetivo común, otra pasada evalúa la viabilidad y una segunda pasada independiente revisa sus fuentes y afirmaciones.
5. Se genera la web, estática y sin dependencias.

## ⚖️ Viabilidad

Para cada medida común se dice **qué haría falta para aprobarla y qué la puede frenar**. No se opina sobre si es buena o mala.

| Obstáculo | Qué se mira |
|---|---|
| 🏛️ **Mayoría** | Si basta con el Gobierno, con una ley ordinaria, con una ley orgánica o si hace falta reformar la Constitución |
| 📜 **Constitución** | Artículos y jurisprudencia del Tribunal Constitucional |
| 🇪🇺 **Derecho de la UE** | Directivas, reglamentos y sentencias del TJUE |
| 🧑‍⚖️ **CEDH** | El Convenio Europeo de Derechos Humanos y el TEDH |
| 🗺️ **Competencias** | Lo que corresponde a las comunidades autónomas |
| 💶 **Coste** | Las reglas fiscales españolas y europeas, y lo que dice la AIReF |
| 🌐 **Tratados** | Compromisos internacionales de España |
| 🔧 **Práctico** | Plazos, medios y otras dificultades |

Las 217 evaluaciones citan **1.086 fuentes abiertas**, preferentemente primarias: BOE, Tribunal Constitucional, EUR-Lex, TJUE, TEDH y AIReF. El marco está en [`data/viabilidad/MARCO.md`](data/viabilidad/MARCO.md) y las instrucciones, en [`data/viabilidad/INSTRUCCIONES.md`](data/viabilidad/INSTRUCCIONES.md).

## 🚧 Límites

- **Los escaños son provisionales.** Salen del escrutinio provisional; el general, con el voto exterior, es del 4 al 7 de diciembre de 2026.
- **El emparejamiento lo hizo una IA.** Se puede haber escapado una medida común, o haberse juntado dos que no lo son. Las instrucciones están en [`data/pares/INSTRUCCIONES.md`](data/pares/INSTRUCCIONES.md).
- **La viabilidad es una foto.** Las leyes, las sentencias y las previsiones fiscales cambian; cada evaluación cita las fuentes de cuando se hizo.
- **No predice.** Dice qué proponen los dos y qué necesitarían, no qué aprobarán.

## ⬅️ Primera parte

**[Programas 29N](https://github.com/Jamarlli/programas29N)** ordena por temas los 28 programas de las generales del 29N, en cinco idiomas. Esta web toma de ahí los extractos de PP y Vox.

## 🤝 Contribuir

Lo que más ayuda es **revisar**: una medida que no es común, una común que falta, un choque que no lo es, o un obstáculo de viabilidad mal fundado. [Abre una issue](https://github.com/Jamarlli/coalicion29N/issues) con el enlace a la medida y, si puedes, la fuente.

---

<details>
<summary><strong>Ver en local y publicar</strong></summary>

Abre `web/index.html` en el navegador, o sirve la carpeta:

```sh
python -m http.server -d web
```

Se publica con Cloudflare Workers (`wrangler.jsonc` sirve `web/`; `web/_headers` pone las cabeceras de seguridad):

```sh
npx wrangler deploy
```

</details>

<details>
<summary><strong>Pipeline</strong></summary>

Todo se ejecuta desde la raíz con `python -I` (Python 3.11, sin dependencias). En Windows, con `PYTHONIOENCODING=utf-8`.

1. `pipeline/preparar.py [--fuente ../programas29N] [--a pp] [--b vox]`: copia en `data/fuente/` los datos de los dos partidos con el commit de Programas 29N del que salen, y reparte los extractos en lotes (`data/pares/<a>-<b>/lote-NN.json`).
2. Un modelo de IA (Claude) lee cada lote siguiendo `data/pares/INSTRUCCIONES.md` y escribe `objetivos-NN.json`: objetivos, medidas, choques y extractos sin medidas.
3. `pipeline/validar.py <lote> <objetivos>`: comprueba estructura, ids, que cada cita sea literal y que todos los extractos estén cubiertos.
4. `data/pares/<a>-<b>/costura.json` (opcional): objetivos y medidas que unen extractos de lotes distintos. Mismo formato, más una lista `quitar` de medidas que sustituye.
5. `pipeline/catalogo.py [--par pp-vox] [--tareas N]`: une los lotes y la costura en `catalogo.json`, con ids estables. Con `--tareas N` reparte las medidas y objetivos comunes en `data/viabilidad/tarea-NN.json`.
6. Un modelo de IA evalúa cada tarea siguiendo `data/viabilidad/INSTRUCCIONES.md` y `MARCO.md`, y escribe `via-NN.json`. Una segunda pasada independiente revisa las fuentes y las afirmaciones (`data/viabilidad/VERIFICAR.md`).
7. `pipeline/validar_via.py <tarea> <via>`: comprueba campos, escalas, coherencia entre veredicto y obstáculos, y fuentes.
8. `pipeline/build_web.py [--par pp-vox]`: vuelve a validarlo todo, genera `web/data.js` y pone la versión en los enlaces de `index.html` para que el navegador no use una copia vieja.

Los escaños y los umbrales de mayoría están en `data/fuente/escanos.json`. En `data/pares/pp-vox/v1/` queda un emparejamiento anterior, hecho con otro criterio, que sirvió de contraste.

</details>

## 📜 Licencias

| Qué | Licencia |
|---|---|
| **Código** (`web/`, `pipeline/`) | [MIT](LICENSE) |
| **Datos propios** (objetivos, medidas, títulos, matices y análisis de viabilidad) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es): puedes reutilizarlos citando la fuente |
| **Fuentes tipográficas** (Newsreader y Schibsted Grotesk, en `web/fonts/`) | SIL Open Font License 1.1 |
| **Los programas electorales** | Son de cada partido. El texto literal de los extractos no está cubierto por ninguna de las dos licencias |
