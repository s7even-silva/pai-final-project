# Mi predicción: ¿lloverá mañana en Tingo María?

Llénala **antes** de bajar o mirar los datos, y no la cambies después. Haz commit de este archivo antes de descargar: así la fecha del commit sirve de prueba.

Fecha en que la escribí: __20 de dic del 2026__

## Predicciones

1. **¿Qué porcentaje de los días llueve en Tingo María?** ("día con lluvia" según la regla que elijas abajo)
   Mi número: __20_ %. Estoy __80_ % seguro de que el valor real está entre __10_ % y _40__ %.

2. **¿La lluvia de hoy ayuda a predecir la de mañana?**
   Si hoy llovió, la probabilidad de que llueva mañana es _40__ %. Si hoy no llovió, es _10__ %.
   Estoy _60__ % seguro de no fallar por más de 10 puntos en ninguno de los dos.

3. **¿La red neuronal le gana a la regresión logística en el test bloqueado?** (gana el score más alto)
   Sí. Estoy __70_ % seguro.

4. **¿El mejor modelo saldrá calibrated, overconfident o underconfident en el test?** (calibrated: cuando dice 70%, llueve más o menos el 70% de esos días)
   Mi respuesta: __overconfident__. Estoy __50_ % seguro.

## Decisiones (marca una opción con [x])

**Lugar y datos (fijo):** Tingo María (lat −9.295, lon −75.998), lluvia diaria de Open-Meteo. Son datos de reanálisis (ERA5): un modelo del clima corregido con observaciones, no un pluviómetro en la ciudad.

**¿Qué es un "día con lluvia"?**
- [X] 1 mm o más en el día, la regla usual en climatología. *Recomendada.*
- [ ] 0.1 mm o más, cualquier llovizna.

**¿Qué años uso?**
- [X] 1980–2026: desde que hay satélites, los datos son más confiables. *Recomendada.*
- [ ] 1940–2026: más datos, pero los antiguos son menos confiables.

**Test bloqueado** (se abre una sola vez, al final):
- [X] 2023-01-01 a 2026-12-19, unos 4 años. *Recomendada: más días para medir la calibración.*
- [ ] 2025-01-01 a 2026-12-19, unos 2 años.

La validación usa los 4 años anteriores al test, y el entrenamiento, todo lo anterior.

**¿Qué sabe el modelo de hoy para predecir mañana?**
- [X] Si llovió, cuánto llovió, la humedad, la presión, la temperatura máxima y mínima, y el mes. *Recomendada: la red necesita varias entradas para tener algo que aprender.*
- [ ] Solo si llovió y el mes.

**¿Incluyo El Niño?** Sería una entrada más: el índice ONI de NOAA, un número por mes que mide qué tan caliente (El Niño) o fría (La Niña) está el agua del Pacífico central.
- [X] Sí, y comparo el score en validación con y sin El Niño. *Recomendada: cuesta poco y es una comparación limpia.*
- [ ] No.

Si lo incluyo, mi predicción: ¿saber si hay El Niño mejora el score en validación? Sí. Estoy __90_ % seguro.

**Modelos (fijo):**
- Regresión logística: P(llueve mañana) = σ(suma ponderada de lo de hoy).
- Red neuronal pequeña: una capa oculta de 8 neuronas, con las mismas entradas.
- Dos referencias simples: "siempre el promedio de días con lluvia" y "solo mirar si hoy llovió".

Elijo el mejor por su score en validación (log₁₀ de la verosimilitud; más alto es mejor). En el test mido todos una sola vez, con el score y el average gap.
