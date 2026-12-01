# Objetivos y medidas de dos partidos que van a gobernar juntos

Tras las generales del 29 de noviembre de 2026 (29N), el PP (132 escaños) y Vox (52) suman mayoría absoluta en el Congreso. Una web quiere responder a una pregunta: **¿qué va a hacer esta coalición?**

Para eso no basta con que los dos hablen del mismo tema. Si los dos dicen «acabaremos con la corrupción», pero cada uno propone medidas distintas, sabemos que comparten el **objetivo**, pero no sabemos **qué medida** se aplicará. La web separa las dos cosas:

- **Medidas comunes:** lo mismo, propuesto por los dos. Es lo más previsible.
- **Objetivos comunes con medidas distintas:** quieren lo mismo, pero cada uno por su camino.
- **Choques:** posturas incompatibles.
- **Lo que propone solo uno.**

La web mostrará tu trabajo como un hecho, con una cita literal de cada programa. Tiene que ser **exacto, completo, justificado y neutral**.

## Entrada
`data/pares/<a>-<b>/lote-NN.json`:
- `par`: los dos partidos. El primero es el lado `a` y el segundo, el lado `b`.
- `bloques[]`: bloques temáticos. Cada uno trae sus `subtemas` (id y nombre) y sus `extractos`. De cada extracto vienen `id`, `partido`, `subtema`, `titular` (orientativo, no es del partido), `pagina` y `texto` (literal).

Además, en `data/pares/<a>-<b>/v1/match-NN.json` está un emparejamiento anterior del mismo lote, hecho con otro criterio: no distinguía objetivos de medidas y solo listaba coincidencias y choques. **Úsalo solo como pista** para no pasar nada por alto. Revisa cada caso contra el texto: muchas de sus coincidencias «parciales» eran objetivos comunes con medidas distintas.

## Definiciones

**Medida:** una acción concreta que el Gobierno o las Cortes pueden ejecutar, y de la que se puede comprobar si se ha cumplido. Por ejemplo:
- aprobar o derogar una ley concreta;
- crear o suprimir un organismo, un impuesto o una ayuda;
- subir o bajar un tipo o una cuantía;
- prohibir u obligar a algo;
- financiar algo con un instrumento concreto.

Ejemplos: «Derogar la Ley de Vivienda», «Deflactar el IRPF», «Prohibir el burka en espacios públicos».

**Objetivo:** el resultado que el partido dice perseguir, sin fijar cómo: «Reducir la inmigración irregular», «Combatir la corrupción», «Abaratar el acceso a la vivienda».

- **Nivel de detalle.** Un objetivo es más amplio que una medida, pero no tanto que no diga nada. «Mejorar España» o «Defender a las familias» son demasiado amplios. «Abaratar la vivienda» o «Reducir la presión fiscal sobre el trabajo» están bien.
- **Tamaño.** Normalmente agrupa de 1 a 10 medidas.

## Qué produces

Una lista de **objetivos**, cada uno con sus **medidas**, más los **choques** y los extractos **sin medidas**.

### Objetivos
- **Si los dos persiguen el mismo objetivo, es UN SOLO objetivo** con las medidas de los dos dentro. Es lo más importante del trabajo: sin eso, la web no puede enseñar «quieren lo mismo, pero proponen cosas distintas». No crees un objetivo para cada partido con nombres casi iguales.
- **Cuándo persigue un partido un objetivo.** Cuando lo declara explícitamente, o cuando propone al menos una medida cuyo texto lo nombra o va inequívocamente dirigida a él. Por ejemplo, «endurecer las penas por malversación» persigue «Combatir la corrupción». No infieras más allá.
- `declaran`: citas en las que un partido enuncia el objetivo como tal, sin medida concreta. Por ejemplo, «Acabaremos con la corrupción». Es opcional. Úsalo sobre todo cuando un partido declara el objetivo pero no propone ninguna medida para él: así la web puede enseñar que ese partido lo quiere, pero no dice cómo.

### Medidas
Cada medida va dentro de un objetivo y lleva `quien`:
- `ambos`: **la misma medida en los dos programas.** La prueba es esta: si el Gobierno aplica la medida tal como la describe uno, ¿cumple también lo que promete el otro?
  - `grado: "igual"`: sí, del todo. Mismo instrumento, misma dirección y alcance parecido. Un lector diría «los dos prometen esto».
  - `grado: "parecida"`: mismo instrumento y misma dirección, pero distinto alcance, intensidad, plazo o destinatarios. Por ejemplo, los dos bajan el IRPF, uno a las rentas medias y bajas y el otro a todos. Lleva `matiz`.
  - Si los instrumentos son distintos, **no es `ambos`**: son dos medidas, una `a` y otra `b`, dentro del mismo objetivo. Por ejemplo, para la corrupción, uno crea una agencia y el otro endurece penas.
- `a` o `b`: **la propone solo ese partido.**
  - Si un extracto de un solo partido contiene varias medidas pequeñas para el mismo objetivo, puedes juntarlas en una entrada con el título de la principal.
  - Las medidas `ambos` siempre van sueltas: una medida, una entrada.
  - Si un extracto largo tiene una medida común y otras propias, saca la común como `ambos` y el resto como medidas propias. El mismo extracto puede aparecer en varias medidas.

### Choques
Un choque es un asunto en el que **los dos toman postura explícita y las posturas son incompatibles**. Por ejemplo, uno quiere mantener o reforzar algo que el otro quiere derogar.
- Que uno proponga algo y el otro calle no es un choque.
- Una diferencia de grado no es un choque.
- `objetivo`: el título del objetivo de este fichero al que afecta, o `""` si no afecta a ninguno.

### Extractos sin medidas
**Todos los extractos del lote tienen que aparecer** en alguna cita (de un objetivo, una medida o un choque) o en `sin_medidas`. Esto garantiza que no se pierde nada.
- `sin_medidas` es para el texto que no propone nada: presentación, diagnóstico, valores o crítica al Gobierno anterior.
- `motivo`: de 1 a 12 palabras.
- Si un extracto propone algo, por pequeño que sea, va en una medida.

## Campos que escribes tú (no son del partido)
- **Títulos.** En infinitivo, usando el vocabulario de los partidos y sin nombrar a ningún partido.
  - Objetivo: de 3 a 12 palabras.
  - Medida: de 3 a 16 palabras.
  - Choque: el asunto en forma de pregunta.
- `subtema`: el id del subtema que mejor describe el objetivo o el choque. Puede ser de cualquier bloque del lote.
- `matiz`: obligatorio en `parecida` y en los choques; vacío en `igual`; no existe en las medidas de un solo partido.
  - Una o dos frases, como mucho 40 palabras.
  - Di qué hace distinto cada uno, nombrándolos por su sigla («el PP», «Vox»).
  - Solo describe: ni «más duro», ni «tímido», ni otros adjetivos que valoren.

## Cita
`cita` es un fragmento **copiado literalmente** del `texto` de su extracto, de 5 a 45 palabras. Es la frase que demuestra la medida o el objetivo.
- Puedes cortar por el principio y el final.
- No puedes cambiar ni saltarte palabras del medio.
- Los `**` y `_` de formato se pueden omitir.

## Salida
Escribe `data/pares/<a>-<b>/objetivos-NN.json` (mismo NN que el lote) con la herramienta Write:

```json
{
 "objetivos": [
  {"titulo": "Abaratar el acceso a la vivienda", "subtema": "vivienda-compra",
   "declaran": {"a": [], "b": []},
   "medidas": [
    {"titulo": "Derogar la Ley de Vivienda", "quien": "ambos", "grado": "igual", "matiz": "",
     "a": [{"id": "pp-0164", "cita": "..."}], "b": [{"id": "vox-0030", "cita": "..."}]},
    {"titulo": "Bajar el ITP en la compra de la primera vivienda", "quien": "ambos", "grado": "parecida",
     "matiz": "El PP lo baja a los menores de 35 años; Vox, a todos los compradores de primera vivienda.",
     "a": [{"id": "pp-0170", "cita": "..."}], "b": [{"id": "vox-0031", "cita": "..."}]},
    {"titulo": "Construir un millón de viviendas", "quien": "a", "a": [{"id": "pp-0163", "cita": "..."}]},
    {"titulo": "Prioridad nacional en la vivienda protegida", "quien": "b", "b": [{"id": "vox-0029", "cita": "..."}]}
   ]}
 ],
 "choques": [
  {"titulo": "¿Qué hacer con la Ley de Violencia de Género?", "subtema": "igu-violencia", "objetivo": "",
   "matiz": "El PP propone ... Vox propone ...", "a": [{"id": "pp-0200", "cita": "..."}], "b": [{"id": "vox-0050", "cita": "..."}]}
 ],
 "sin_medidas": [{"id": "pp-0001", "motivo": "presentación del programa"}]
}
```

Los ids y las medidas del ejemplo son inventados: usa los del lote. Ordena los objetivos por bloque, en el orden del lote. Dentro de cada objetivo, pon primero las medidas `ambos`.

## Cómo trabajar
1. Lee **todos** los extractos del lote, de los dos partidos. No te fíes del `titular`.
2. Haz el mapa de objetivos de cada partido y une los que son el mismo objetivo.
3. Dentro de cada objetivo compartido, compara medida a medida con la prueba de `ambos`.
4. Revisa `v1/match-NN.json` para ver si te dejas algo.
5. Escribe el fichero y valida.

## Comprobación (obligatoria)
```
python -I pipeline/validar.py data/pares/<a>-<b>/lote-NN.json data/pares/<a>-<b>/objetivos-NN.json
```
Ejecútalo desde la raíz del proyecto y corrige hasta que diga `OK`. Los errores más frecuentes:
- una cita que no es literal;
- un extracto que no aparece en ningún sitio.

## Informe final
- Resultado del validador.
- Cifras:
  - objetivos: comunes, solo de `a` y solo de `b`;
  - de los comunes, cuántos tienen al menos una medida `ambos`;
  - medidas `ambos` (iguales y parecidas);
  - choques.
- Las dudas más difíciles. Por ejemplo, casos al límite entre `ambos` y dos medidas distintas, o entre objetivo común y objetivos distintos, y qué decidiste.
- Medidas de tu lote que pueden tener pareja en un bloque de **otro** lote: el id y qué buscarías.

No pegues el JSON.
