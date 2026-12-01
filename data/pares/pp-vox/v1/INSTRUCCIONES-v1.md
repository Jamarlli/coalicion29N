# Emparejar las propuestas de dos partidos

Una web compara los programas electorales de dos partidos que pueden gobernar juntos tras el 29N (generales del 29 de noviembre de 2026). Su pregunta es: **¿qué proponen los dos, y por tanto es lo más previsible que se haga, y dónde chocan?**

La web enseña cada coincidencia y cada choque con **una cita literal de cada programa**. Lo va a mostrar como un hecho, así que tu trabajo tiene que ser **exacto, justificado y neutral**.

## Entrada
`data/pares/<a>-<b>/lote-NN.json`:
- `par`: los dos partidos. El primero es el lado `a` y el segundo, el lado `b`.
- `bloques[]`: bloques temáticos. Cada uno trae sus `subtemas` (id y nombre) y sus `extractos`. De cada extracto vienen `id`, `partido`, `subtema`, `titular` (orientativo, no es del partido), `pagina` y `texto` (literal).

Los extractos ya están clasificados por subtema, pero una coincidencia puede unir extractos de subtemas o bloques distintos del lote. Busca en todo el lote.

## Qué buscar

### Coincidencias
Una coincidencia es **una medida o un compromiso concreto que proponen los dos partidos**. Algo que un Gobierno puede hacer o dejar de hacer: aprobar, derogar, bajar, subir, crear, suprimir, prohibir, financiar…

- **Lo que no cuenta.** Mencionar el mismo tema no basta. Las declaraciones genéricas de principios («defenderemos a las familias», «apoyaremos al campo») no cuentan solas. Una inferencia («si propone X, seguramente quiere Y») tampoco.
- **Una coincidencia, una medida.** No juntes «seguridad» entera en una. Si los dos proponen endurecer las penas por okupación y además agilizar los desalojos, son dos coincidencias. Pero si es lo mismo dicho de dos formas, es una.
- **Varios extractos.** Si varios extractos del mismo partido sostienen la misma coincidencia, ponlos todos en su lado, cada uno con su cita.
- **Un extracto en varias coincidencias.** Vale: un extracto largo puede contener varias medidas.

`grado`:
- `pleno`: los dos proponen lo mismo, en la misma dirección y con un alcance parecido. Un lector diría «los dos prometen esto».
- `parcial`: van en la misma dirección pero difieren en alcance, intensidad, plazo o instrumento. Por ejemplo, uno baja el IRPF a las rentas bajas y el otro a todos.

### Choques
Un choque es un asunto en el que **los dos toman postura explícita y las posturas son incompatibles**: uno quiere mantener o reforzar algo que el otro quiere derogar, o proponen soluciones opuestas para lo mismo.

- Que uno proponga algo y el otro no diga nada **no es un choque**. Eso la web lo muestra aparte, solo.
- Una diferencia de grado dentro de la misma dirección **no es un choque**. Es una coincidencia `parcial`.

## Campos que escribes tú (no son del partido)

- `titulo`:
  - En una coincidencia, la medida común en infinitivo, de 3 a 14 palabras: «Derogar la Ley de Memoria Democrática», «Bajar el IVA de la luz y el gas».
  - En un choque, el asunto como pregunta: «¿Qué hacer con la Ley de Violencia de Género?».
  - Usa el vocabulario de los partidos. Si usan palabras distintas para lo mismo, elige la más descriptiva. No nombres a ningún partido.
- `subtema`: el id del subtema que mejor describe la coincidencia o el choque. Puede ser de cualquier bloque del lote.
- `matiz`:
  - Obligatorio en `parcial` y en los choques; vacío en `pleno`.
  - Una o dos frases, como mucho 40 palabras. Di qué hace distinto cada uno, nombrándolos por su sigla tal como vienen en `par` («el PP», «Vox»).
  - Solo describe: nada de «más duro», «radical», «tímido» ni otros adjetivos que valoren.

Ningún campo tuyo valora ni predice. La web ya explica qué significa coincidir.

## Cita
`cita` es un fragmento **copiado literalmente** del `texto` de su extracto, de 5 a 45 palabras. Es la frase que demuestra la propuesta:
- Puedes cortar por el principio y por el final.
- No puedes cambiar ni saltarte palabras del medio.
- Los asteriscos `**` y guiones bajos `_` de formato se pueden omitir.

## Salida
Escribe `data/pares/<a>-<b>/match-NN.json` con la herramienta Write:

```json
{
 "coincidencias": [
  {"titulo": "Derogar la Ley de Memoria Democrática", "subtema": "igu-memoria", "grado": "pleno", "matiz": "",
   "a": [{"id": "pp-0123", "cita": "..."}],
   "b": [{"id": "vox-0045", "cita": "..."}]}
 ],
 "choques": [
  {"titulo": "¿Qué hacer con la Ley de Violencia de Género?", "subtema": "igu-violencia", "matiz": "El PP propone ... Vox propone ...",
   "a": [{"id": "pp-0200", "cita": "..."}],
   "b": [{"id": "vox-0050", "cita": "..."}]}
 ]
}
```

Los ids de los ejemplos son inventados: usa los del lote. Ordena las coincidencias por bloque, en el orden del lote.

## Cómo trabajar
1. Lee **todos** los extractos del lote, de los dos partidos. No te fíes del `titular` ni de la ruta.
2. Para cada propuesta del partido con menos extractos, busca si el otro propone lo mismo, algo en la misma dirección o lo contrario. Luego repasa en sentido inverso.
3. Escribe el fichero.

## Comprobación (obligatoria)
Ejecuta desde la raíz del proyecto:

```
python -I pipeline/validar.py data/pares/<a>-<b>/lote-NN.json data/pares/<a>-<b>/match-NN.json
```

Corrige hasta que diga `OK`. El error más frecuente es una cita que no es literal: cópiala tal cual del texto.

## Informe final
- Resultado del validador.
- Número de coincidencias (plenas y parciales) y de choques.
- Las dudas: casos que estuvieron a punto de entrar y por qué los dejaste fuera.
- Propuestas de tu lote que creas que pueden tener pareja en **otro** bloque que no está en tu lote (por ejemplo, una medida de vivienda que el otro partido pone en inmigración). Da el id y qué buscarías.

No pegues el JSON.
