# AI notes

Herramienta: Claude Code (modelo Claude Opus 5.5, de Anthropic), en VS Code. Estas notas sirven para declarar el uso de IA al entregar (ver `AI-POLICY.md`).
El trabajo de las cuatro ciudades está en `ciudades/`; el de todo el Perú, en `peru/`.

## Lo que hizo o decidió el estudiante

- Eligió el tema (sismos en Lima) entre las ideas que propuso la IA, y la pregunta: ¿Lima "debe" un terremoto?
- Pidió datos del Perú, con Lima como foco y otras ciudades para comparar, en vez de datos de todo el mundo.
- Propuso separar los datos por tiempo: entrenar hasta cierto año y validar con los años siguientes, como si el modelo se hubiera entrenado en el pasado.
- Propuso tener en cuenta las placas y la profundidad de los sismos. De ahí salió el modelo B (sismos someros y profundos por separado).
- Escribió sus predicciones en `ciudades/prediccion.md` antes de ver resultados. La plantilla es de la IA; las respuestas son suyas.
- Descargó los datos de las ciudades con el comando que le dio la IA.
- Pidió ordenar el proyecto en dos carpetas: una para las ciudades y otra para todo el Perú.
- Propuso una segunda pregunta (un sismo en cualquier parte del Perú) y decidió hacer ese análisis por su cuenta, a partir del de las ciudades.
- Encontró en datosabiertos.gob.pe el catálogo sísmico del IGP (1960–2025), lo descargó y preguntó si conviene más que el del USGS.
- Pendiente: qué significan los resultados, cuándo abrir los tests bloqueados y si entrega PDF o app.

## Lo que hizo la IA

- Propuso las ideas de proyecto y, para la elegida, el modelo (proceso de Poisson + ley de Gutenberg-Richter), la fuente de datos (catálogo ComCat del USGS) y el radio de 300 km.
- Propuso las decisiones técnicas fijadas en `ciudades/prediccion.md`: sismos M≥4.5 desde 1973, quitar réplicas con Gardner-Knopoff, corte de profundidad en 60 km y los periodos 1973–2000 (entrenamiento), 2001–2010 (validación) y 2011–2026 (test). El estudiante las aceptó.
- Buscó referencias y proyectos parecidos (para aprender de sus errores) y verificó que los DOI existen.
- Escribió `ciudades/analisis.py` y lo corrió con los datos hasta 2010. Al 17-dic-2026, el test bloqueado (2011–2026) no se ha abierto.
- La opción `--revisar` de `ciudades/analisis.py` usa catálogos simulados, marcados así en el código y en lo que imprime. Todo lo demás usa datos reales del USGS.
- Escribió `teoria.md`, que explica de dónde salen las fórmulas.
- Llenó este archivo y `SOURCES.md`.
- Ordenó las carpetas: el starter pack quedó en la carpeta principal, y el trabajo de las ciudades, en `ciudades/`.
- Para todo el Perú, solo dio orientación: el comando de descarga, la lista de cambios al script y la sección 14 de `teoria.md`. Antes de dar el comando comprobó dos cosas, sin bajar los datos nuevos: que la columna `place` del USGS sirve para quedarse con el Perú (lo vio en los archivos de las ciudades) y que la descarga cabe en una sola consulta (con el servicio de conteo del USGS).
- Revisó el catálogo del IGP que bajó el estudiante (formato, cobertura, completitud) y lo comparó con los datos del USGS de las ciudades, usando solo sismos hasta 2010 (los tests siguen cerrados).
