# AI notes

Herramienta: Claude Code (modelo Claude Opus 5.5, de Anthropic), en VS Code. Estas notas sirven para declarar el uso de IA al entregar (ver `AI-POLICY.md`).

## Cómo salió la idea

- El estudiante empezó con un proyecto sobre sismos en Lima. El 20-dic-2026 lo dejó porque quería dos cosas: que la probabilidad la diera una regresión logística o una red neuronal pequeña (de los últimos temas del curso), y un proyecto más simple. Ese trabajo quedó en el historial de git (commit `f9901d9`).
- Pidió ideas con la esencia de las de la web del curso: simples, sin muchos matices y rápidas de programar, no necesariamente del mismo tipo de tema. La IA propuso tres opciones: lluvia en Tingo María, calibración de los ratings de ajedrez o seguir con los sismos. Tingo María salió de que, al empezar, el estudiante había pedido ideas ligadas a la selva y a Tingo María.
- El estudiante eligió "¿Lloverá mañana en Tingo María?".

## Lo que hizo o decidió el estudiante

- Decidió cambiar de proyecto para que el modelo fuera una regresión logística o una red neuronal.
- Eligió la pregunta entre las opciones de la IA.
- Preguntó si el modelo tendría en cuenta los factores de los que depende la lluvia: lo del día, el mes y factores climáticos como El Niño. De ahí salió la opción de incluir El Niño.
- Pendiente: escribir su predicción y elegir las opciones en `lluvia/prediccion.md`, antes de bajar los datos.

## Lo que hizo la IA

- Propuso las tres opciones y comprobó que los datos de Open-Meteo y de Lichess se pueden bajar, sin mostrarle al estudiante datos de lluvia de Tingo María.
- A pedido del estudiante, borró del repositorio los archivos de los sismos y el zip del starter pack, y devolvió `SOURCES.md` a la plantilla del curso.
- Escribió la plantilla `lluvia/prediccion.md`. Las preguntas y las opciones son de la IA; las respuestas y las elecciones son del estudiante.
- Agregó a la plantilla la opción de incluir El Niño (índice ONI de NOAA) y comprobó que ese archivo se puede bajar.
