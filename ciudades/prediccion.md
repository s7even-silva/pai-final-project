# Mi predicción (antes de ver los datos)

Fecha: jueves 17 de diciembre de 2026

> Llena los espacios con tu intuición, **sin abrir los datos**. No hay respuestas correctas.
> El curso pide escribirla antes para que después compares tu intuición con lo que dice el modelo.

1. Probabilidad de que haya al menos un sismo de magnitud 7 o más a menos de 300 km de Lima
   en los próximos 10 años: __90%__%
   Estoy __80__% seguro de que el modelo dará un valor entre __70__% y __95__%.

2. ¿Lima "debe" un terremoto (o sea, el riesgo es mayor ahora porque hace mucho que no hay uno grande)?
   Creo que __sí__, porque __lleva tiempo sin pasar y muchos medios lo sospechan igual__.

3. De Lima, Arequipa, Trujillo y Tingo María, la que más tiembla es __Lima__ (seguro al __70%__%, __todo el país está en zona sísmica__).

4. Creo que ganará el modelo __B__ (A: todos los sismos juntos / B: separados por profundidad), seguro al __80__%.

## Decisiones fijas desde hoy

- Datos: catálogo del USGS, sismos de magnitud 4.5 o más desde 1973, a menos de 300 km de cada ciudad.
- Pregunta principal: sismos de magnitud 7 o más (Mw).
- Réplicas: se quitan con el método de Gardner-Knopoff.
- Profundidad: corte en 60 km para el modelo B.
- Entrenamiento 1973–2000, validación 2001–2010, prueba 2011–2026. La prueba se abre una sola vez, al final.
