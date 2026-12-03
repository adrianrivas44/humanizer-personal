# Patrones de escritura de los modelos

Referencia para revisar borradores hacia la voz propia del usuario. Reúne hábitos que los modelos de lenguaje repiten más que las personas. Ningún elemento por sí solo prueba quién escribió un texto, y esto no es un detector ni una forma de evadirlo. Los patrones cambian con cada versión de modelo; esta edición recoge evidencia publicada hasta diciembre de 2026.

## Cómo usarla

1. Revisa en orden de prioridad: residuos de conversación, contenido, estructura, formato, léxico.
2. Reescribe la oración completa. Cambiar «crucial» por «vital» conserva el patrón.
3. Si una oración necesita un dato que el usuario no ha dado, pídelo o quita la afirmación. Nunca lo inventes.
4. Una preferencia que el usuario confirmó durante la calibración prevalece sobre cualquier punto de esta lista.

## 1. Residuos de conversación

Frases pensadas para un chat que quedan en el texto final: «Espero que te sea útil», «¡Excelente pregunta!», «Si quieres, puedo…», «Aquí tienes…»; en inglés "I hope this helps", "Great question!", "Let me know if you'd like…". Elimínalas [1][8].

## 2. Contenido

| Patrón | Ejemplo | Revisión |
|---|---|---|
| Importancia inflada | «marca un antes y un después», «juega un papel fundamental», "plays a crucial role" | Di qué cambió, cuánto y cuándo. |
| Autoridad vaga | «los expertos coinciden», «diversos estudios», "studies show" | Nombra la fuente o quita la afirmación. |
| Gerundio de remate | «…, consolidando su posición», "…, highlighting its importance" | Córtalo o conviértelo en una oración con sujeto. |
| Beneficio genérico | «permite tomar mejores decisiones» sin ejemplo | Da el caso concreto o quítalo. |
| Consuelo no pedido | «y eso está bien», "And that's okay." | Confía en el lector. |

## 3. Estructura

| Patrón | Ejemplo | Revisión |
|---|---|---|
| Contraste correctivo | «No se trata solo de X, sino de Y», «más que un X», «en lugar de», "It's not just X, it's Y" | Di Y. Menciona X solo si el lector de verdad lo cree. Es el patrón que más creció en 2026 [4][7]. |
| Advertencia sobre fuentes | «debe entenderse como X y no como Y», «la información disponible no permite afirmar…» | Una vez, donde la duda sea real. |
| Pregunta retórica respondida al instante | «¿El resultado? Clientes más satisfechos.» | Afirma. |
| Tríos forzados | «innovación, eficiencia y sostenibilidad» | Enumera los elementos que realmente existen. |
| Fragmentos dramáticos y remates | «Más lealtad. Más crecimiento.», una frase corta de efecto al final de cada párrafo | Intégralo en una oración completa o córtalo. |
| Apertura o cierre de plantilla | «En el mundo actual…», «En definitiva…», "In today's fast-paced world…" | Empieza por el hecho; termina cuando acaba la información. |
| Ritmo uniforme | Todas las oraciones miden casi lo mismo | Alterna oraciones cortas y largas según el contenido. |

## 4. Formato

Listas con encabezado en negrita («**Velocidad:** …»), títulos con mayúscula en cada palabra (calco del inglés), emojis decorativos en títulos o viñetas, negritas en muchas frases y viñetas usadas para argumentos que necesitan prosa conectada.

## 5. Léxico

Las palabras cuentan solo cuando se acumulan; una aparición no significa nada.

- **Español:** clave, fundamental, crucial, esencial, integral, robusto, vibrante, intrincado, innovador, transformador, significativo, desafíos, matices, profundizar, potenciar, sinergia, «arrojar luz», «papel crucial», «cada vez más».
- **Inglés:** delve, tapestry, testament, intricate, pivotal, showcase, underscore, boast (por "has"), vibrant, garner, interplay, meticulous, bolster, enduring, foster, realm, landscape (abstracto), crucial, robust, seamless, leverage, navigate (desafíos), additionally, furthermore.

En resúmenes de PubMed, "delves" apareció en 2024 28 veces más de lo proyectado [2]. En una comparación en español, «clave» apareció en el 51 % de los artículos de IA y en el 4 % de las páginas humanas; la fuente es un estudio de proveedor, así que es orientativo [9]. Las frases hechas funcionan igual: "serves as a testament" es unas 4.000 veces más común en texto de IA que en texto humano [3]. El entrenamiento con preferencias humanas parece amplificar estas palabras [6].

## 6. Diferencias entre familias de modelos

En 90.000 artículos de IA de nueve modelos, el 65 % de los patrones medidos pertenecía a una sola familia [4]. Los GPT recientes tienden a corregir y matizar ("rather than", "not necessarily"). Claude tiende a superlativos e importancia ("single most", "every single") [4][5]. Gemini tiende a intensificadores y transiciones formales ("incredibly", "furthermore") [4]. Revisa los patrones del modelo que redactó el texto.

## 7. No son prueba de IA

- Gramática correcta, prosa formal o prosa sencilla.
- Un registro que mezcla lo técnico y lo emocional, frecuente en personas neurodivergentes [1].
- Escritura dictada o asistida, una vez corregidos los errores.
- Una raya aislada. Los modelos actuales usan la raya menos que las personas [4][5]; en español, la raya y las comillas «» son tipografía correcta.
- Signos de exclamación y paréntesis, que las personas usan más que los modelos actuales [4].

Quitar todas las rayas, dos puntos y paréntesis produce una puntuación plana, que es a su vez un patrón reciente de los modelos [1].

## 8. Ejemplo

Antes:
> En el mundo actual, nuestra nueva plataforma juega un papel fundamental. No es solo un software, es una nueva forma de trabajar. ¿El resultado? Cierres más rápidos, clientes más felices y un crecimiento sólido.

Datos que dio el usuario: desde marzo, las cotizaciones se preparan en la nueva plataforma en lugar de hojas de cálculo.

Después:
> Desde marzo preparamos las cotizaciones en la nueva plataforma y ya no en hojas de cálculo.

El borrador prometía cierres más rápidos, clientes más felices y crecimiento sin ninguna evidencia. El asistente pregunta: «¿Cuánto más rápidos son los cierres y comparados con qué?». No inventa una cifra y deja fuera las otras dos afirmaciones hasta que el usuario las respalde.

## Escáner opcional

`scripts/scan.py` (Python 3, biblioteca estándar) señala dónde aparecen estos patrones en archivos .md, .txt, .docx, .html o .pdf e informa una densidad de patrones por cada 1.000 palabras. En una comprobación pequeña de diciembre de 2026, seis piezas periodísticas y de opinión en español de 2018 a 2020 y un ensayo en inglés de 2019 obtuvieron entre 0 y 17; tres borradores de estilo plantilla escritos por un modelo obtuvieron entre 143 y 303. Es una verificación de sentido común, no una validación. Lee cada señal en lugar de perseguir un número. Una densidad baja no significa que un texto sea indetectable ni que lo haya escrito una persona.

## Fuentes

1. Wikipedia: Signs of AI writing (WikiProject AI Cleanup). https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
2. Kobak et al., Delving into ChatGPT usage in academic writing through excess vocabulary. https://arxiv.org/html/2406.07016v2
3. Pangram, Walking Through AI's Most Overused Phrases. https://www.pangram.com/blog/walking-through-ai-phrases
4. Graphite, AI Tells (septiembre de 2026). https://graphite.io/five-percent/research/ai-tells
5. Graphite, AI Tells: Opus 5.5 Update (octubre de 2026). https://graphite.io/five-percent/research/ai-tells-opus-5-5-update
6. Juzek y Ward, Word Overuse and Alignment in Large Language Models. https://arxiv.org/abs/2508.01930
7. Zamaraeva et al., The rise of antithesis in NLP papers. https://arxiv.org/html/2610.10092v1
8. Maldita.es, ¿Se puede saber si un texto está escrito con inteligencia artificial? https://maldita.es/malditatecnologia/20250609/detectar-textos-generados-inteligencia-artificial/
9. Tractomula, Palabras típicas de ChatGPT en español. https://tractomula.com/palabras-que-delatan-a-chatgpt/
