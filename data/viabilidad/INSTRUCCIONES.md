# Evaluar la viabilidad de medidas y objetivos comunes

Lee primero `data/viabilidad/MARCO.md`. Tiene la aritmética parlamentaria, qué mirar, qué fuentes valen y la escala de veredictos. Es obligatorio.

## Entrada
`data/viabilidad/tarea-NN.json` trae una lista `items`. Cada item es:
- `tipo: "medida"`: una medida que **proponen los dos partidos**. Trae `titulo`, `grado` (`igual` o `parecida`), `matiz` y las citas literales de cada programa (`pp`, `vox`).
- `tipo: "objetivo"`: un objetivo que **persiguen los dos**, cada uno con sus propias medidas (`medidas_pp`, `medidas_vox`, `medidas_comunes`).
  - Aquí evalúas si el objetivo es alcanzable y qué lo limita.
  - Señala en concreto qué medidas de cada partido tienen obstáculos serios. No hace falta repetir lo que ya se evalúa en las medidas comunes.

Evalúa **lo que dicen las citas**, no lo que supones que quieren decir. Si una medida es `parecida`, evalúa lo común. Si la diferencia entre los dos cambia la viabilidad, explícalo: por ejemplo, «la versión del PP cabe en la directiva; la de Vox, no».

## Cómo investigar
1. Para cada item, identifica la norma o normas afectadas y búscalas: BOE, EUR-Lex, TC, TJUE y TEDH.
2. Comprueba el estado actual, a noviembre de 2026, con búsquedas web:
   - ¿Se ha reformado ya?
   - ¿Hay sentencias recientes?
   - ¿Hay recursos pendientes?
3. **Abre cada fuente que vayas a citar** (WebFetch) y comprueba que dice lo que vas a decir.
4. **Reutiliza lo que ya has encontrado.** Muchos items comparten norma: la Constitución, la LOREG, la Directiva del IVA… Dentro de tu fichero, cada fuente se define una vez por item, pero puedes reusar la URL en todos.

Gasta lo que haga falta: es mejor un item bien fundamentado que tres al tuntún. Si no encuentras fuente para una afirmación, quítala o baja la `confianza`.

## Salida
Escribe `data/viabilidad/via-NN.json` (mismo NN que la tarea) con la herramienta Write. Hay una evaluación por item y en el mismo orden:

```json
{
 "evaluaciones": [
  {
   "id": "m-derogar-la-ley-de-vivienda",
   "via": "Ley ordinaria que derogue la Ley 12/2023, por el derecho a la vivienda",
   "mayoria": "simple",
   "alcanza": true,
   "veredicto": "condiciones",
   "confianza": "alta",
   "resumen": "Basta una ley ordinaria. La parte de la ley que regula los precios del alquiler solo se aplica en las zonas que declaran las comunidades, así que derogarla no obliga a las comunidades a nada más.",
   "estado": "En vigor desde mayo de 2023. El TC avaló la mayor parte en la STC 79/2024.",
   "obstaculos": [
    {"tipo": "competencias", "nivel": "medio",
     "texto": "La vivienda es competencia de las comunidades (art. 148.1.3.ª CE). Derogar la ley estatal no impide que una comunidad mantenga su propia regulación.",
     "fuentes": ["S1", "S2"]}
   ],
   "fuentes": [
    {"id": "S1", "titulo": "Ley 12/2023, de 24 de mayo, por el derecho a la vivienda", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2023-12203", "tipo": "norma", "dice": "…"},
    {"id": "S2", "titulo": "STC 79/2024", "url": "https://hj.tribunalconstitucional.es/…", "tipo": "jurisprudencia", "dice": "…"}
   ]
  }
 ]
}
```

El ejemplo es ilustrativo: **no copies sus datos**. Compruébalo todo.

### Campos
- `id`: el del item.
- `via`: qué hay que aprobar, cambiar o derogar, y con qué instrumento. Como mucho 30 palabras. En un objetivo, la vía principal o `""`.
- `mayoria`: lo que exige la vía principal:
  - `gobierno`: un reglamento o un acto del Gobierno;
  - `simple`;
  - `absoluta`;
  - `tres_quintos`;
  - `dos_tercios`: reforma constitucional;
  - `otros`: depende de otros actores, como la UE por unanimidad, las comunidades o terceros países;
  - `no_aplica`.
- `alcanza`: `true` si la mayoría de PP y Vox (184 en el Congreso, mayoría del PP en el Senado) basta para la parte que depende de las Cortes y el Gobierno.
- `veredicto`: `via_libre`, `condiciones`, `dificil`, `bloqueada` o `vaga`. Los criterios están en el MARCO.
- `confianza`: `alta`, `media` o `baja`.
- `resumen`: de 15 a 50 palabras. Es lo que verá el lector primero. Di lo esencial: qué necesita y con qué choca.
- `estado`: la situación actual, en 45 palabras como mucho, o `""`.
- `obstaculos[]`:
  - `tipo`: `rango`, `constitucion`, `ue`, `cedh`, `competencias`, `coste`, `tratados` o `practico`.
  - `nivel`: `bloquea`, `alto`, `medio` o `bajo`.
  - `texto`: de 10 a 70 palabras.
  - `fuentes`: ids de `fuentes`, como mínimo uno.
  - Ordénalos de más a menos grave.
  - Si no hay obstáculos relevantes, la lista va vacía y el veredicto es `via_libre`.
- `fuentes[]`:
  - `id`: `S1`, `S2`…
  - `titulo`: el nombre oficial de la norma o la sentencia, o el título del documento.
  - `url`: https.
  - `tipo`: `norma`, `jurisprudencia`, `oficial`, `estudio` o `prensa`.
  - `dice`: de 5 a 35 palabras.
  - Las fuentes que no cita ningún obstáculo también valen si sostienen el `resumen` o el `estado`.

### Coherencia (el validador la comprueba)
- `via_libre`: ningún obstáculo `alto` ni `bloquea`.
- `dificil`: al menos uno `alto` o `bloquea`.
- `bloqueada`: al menos uno `bloquea`.
- `mayoria` `tres_quintos` o `dos_tercios` implica `alcanza: false`.

## Comprobación (obligatoria)
```
python -I pipeline/validar_via.py data/viabilidad/tarea-NN.json data/viabilidad/via-NN.json
```
Ejecútalo desde la raíz y corrige hasta que diga `OK`.

## Informe final
- Resultado del validador.
- Recuento de veredictos.
- Los 3 a 5 hallazgos más relevantes.
- Las afirmaciones de las que estés menos seguro, para que otro las verifique.
- Las URLs que no pudiste abrir.

No pegues el JSON.
