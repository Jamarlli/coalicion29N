# Verificar las evaluaciones de viabilidad

Otro agente ha evaluado la viabilidad de unas medidas y objetivos comunes del PP y de Vox, siguiendo `MARCO.md` e `INSTRUCCIONES.md` (léelos enteros). Tu trabajo es **comprobarlo como un revisor escéptico** y corregir lo que esté mal. La web lo publicará como hecho, así que un error aquí es un error publicado.

## Qué comprobar
Para cada evaluación de `via-NN.json`, con su item en `tarea-NN.json`:

1. **Fuentes.** Abre con WebFetch cada URL citada, como mínimo las que sostienen obstáculos `bloquea` o `alto` y las de evaluaciones con `confianza` media o baja.
   - ¿Existe y es la norma, sentencia o documento que dice el `titulo`?
   - ¿Dice de verdad lo que pone `dice`?
   - ¿Está vigente? Busca si la norma se ha modificado o derogado, o si la sentencia se ha matizado.
   - Si una URL no abre, busca otra fuente que diga lo mismo y cámbiala. Si no encuentras ninguna, quita la afirmación.
2. **Afirmaciones jurídicas.**
   - ¿El artículo citado es el correcto?
   - ¿La mayoría exigida es la correcta? Por ejemplo, ¿es materia de ley orgánica (art. 81 CE) o no?
   - ¿El obstáculo europeo existe de verdad? Distingue entre competencia exclusiva de la UE, una directiva que fija mínimos o máximos y una simple recomendación.
   - ¿El reparto competencial es correcto?
3. **Proporción.**
   - ¿Está bien el nivel de cada obstáculo?
   - ¿Falta algún obstáculo evidente? Por ejemplo, una directiva europea sobre la materia, una sentencia del TC o del TJUE, o competencias autonómicas exclusivas.
   - ¿Sobra alguno especulativo?
   - ¿Encaja el veredicto con los obstáculos?
4. **Fidelidad al programa.** ¿Se evalúa lo que dicen las citas, y no algo más fuerte o más débil?
5. **Neutralidad.** Ningún adjetivo que valore la medida; solo qué exige y con qué choca.

## Cómo corregir
- Edita `via-NN.json` directamente y vuelve a validar:
  `PYTHONIOENCODING=utf-8 python -I pipeline/validar_via.py data/viabilidad/tarea-NN.json data/viabilidad/via-NN.json` hasta OK.
- Cambia solo lo que esté mal o mal fundamentado. Si cambias un veredicto o un nivel, deja la justificación en el `texto` del obstáculo y su fuente.
- Si tras revisar no puedes confirmar una afirmación importante, baja la `confianza` y dilo en el `resumen`.

## Informe final (breve, sin pegar JSON)
- Cuántas evaluaciones revisaste y cuántas fuentes abriste.
- Cada corrección en una línea: id, qué estaba mal y cómo quedó.
- Los veredictos cambiados.
- Lo que sigue dudoso.
