# La teoría detrás del análisis

Cada sección explica una parte de `ciudades/analisis.py`: qué dice la fórmula, de dónde sale y por qué la usamos.
Los números de ejemplo son de tus datos de Lima entre 1973 y 2010. El test (2011–2026) sigue cerrado.

## 0. La historia del modelo

En el curso, un **modelo** es una historia de cómo se generan los datos, con **parámetros**. La nuestra:

1. Los sismos **principales** a menos de 300 km de Lima llegan al azar, a un ritmo constante de **λ** sismos por año (contando los de magnitud ≥ Mc).
2. Cada sismo trae una magnitud al azar. Las magnitudes grandes son exponencialmente más raras, y el parámetro **b** dice qué tan rápido se vuelven raras.
3. Las **réplicas** no siguen esta historia (llegan en racimos detrás de un sismo grande), así que se quitan antes.

Solo hay dos parámetros, λ y b (en el modelo B, un par por cada grupo de profundidad; ver la sección 9). Con ellos se responde la pregunta: ¿qué probabilidad hay de al menos un sismo M≥7 en los próximos t años?

## 1. El proceso de Poisson: de dónde sale 1 − e^(−λt)

**De dónde sale.** Parte t años en n pedacitos muy cortos. En cada pedacito ocurre un sismo con probabilidad p = λt/n, sin importar los demás pedacitos (una Bernoulli). El número total de sismos es entonces una binomial(n, p). Si haces los pedacitos cada vez más cortos (n → ∞), la binomial se convierte en una **Poisson** de media λt:

    P(N = k) = e^(−λt) · (λt)^k / k!

Con k = 0, P(ningún sismo) = e^(−λt). Por eso:

    P(al menos un sismo en t años) = 1 − e^(−λt)

Ejemplo: si λ = 0.03 sismos M≥7 por año, en 10 años P = 1 − e^(−0.3) ≈ 26%.

**Qué supone.**
- (a) Los sismos no se influyen entre sí.
- (b) El ritmo λ no cambia con el tiempo.
- (c) No ocurren dos sismos en el mismo instante.

**La consecuencia clave: no tiene memoria.** El tiempo hasta el próximo sismo sigue una distribución exponencial: P(esperar más de t años) = e^(−λt). Si ya esperaste s años sin sismo, la probabilidad de esperar t años más es

    P(T > s + t | T > s) = e^(−λ(s+t)) / e^(−λs) = e^(−λt)

Es lo mismo que si recién empezaras a esperar. **En este modelo Lima no "debe" nada**: el tiempo sin sismos no cambia la probabilidad. Eso es justo lo que pone a prueba tu pregunta 2.

En el código: `prob()`.

## 2. Comprobar que el modelo de Poisson sirve

Hay dos pruebas simples, hechas con los sismos M≥5.1 de 1973–2000.

**El índice de dispersión: varianza / media de los conteos por año.**
- En una Poisson la varianza es igual a la media, así que el índice debería salir cerca de 1.
- Si sale mucho mayor, los sismos vienen en racimos.
- En tus datos: **2.42 con réplicas y 1.15 sin réplicas**.

**Las esperas entre sismos.**
- Por la falta de memoria, las esperas deberían seguir una exponencial.
- El test de Kolmogorov-Smirnov (KS) compara la forma de las esperas reales con la de una exponencial. Un p alto significa "no hay evidencia en contra".
- En tus datos: **p = 0.07 con réplicas y p = 0.70 sin réplicas**.

En el código: `chequeo_poisson()`. En `ciudades/figuras/2_acumulado.png` las réplicas se ven como saltos.

## 3. Quitar réplicas (Gardner y Knopoff, 1974)

**Por qué.** Un sismo grande provoca cientos de réplicas, y eso rompe el supuesto (a): los sismos dejan de ser independientes.

**Cómo.** Cada sismo principal tiene una ventana. Sus réplicas son los sismos de igual o menor magnitud que llegan después, dentro de una distancia y de un tiempo que crecen con la magnitud M del principal:

    distancia(M) = 10^(0.1238·M + 0.983) km
    tiempo(M)    = 10^(0.5409·M − 0.547) días   si M < 6.5
                 = 10^(0.032·M + 2.7389) días   si M ≥ 6.5

| Magnitud | Distancia | Tiempo |
|---|---|---|
| 5 | 40 km | 5 meses |
| 6 | 53 km | 1.4 años |
| 7 | 71 km | 2.5 años |
| 8 | 94 km | 2.7 años |

Ejemplo con tus datos: el sismo M7.2 del 9 de noviembre de 1974 llegó 37 días después del M7.6 del 3 de octubre de 1974 y cayó dentro de su ventana, así que cuenta como réplica. Por eso, sin réplicas, entre 1973 y 2010 quedan solo dos sismos M≥7: Lima 1974 y Pisco 2007.

**De dónde salen las fórmulas.** No vienen de una teoría. Gardner y Knopoff estudiaron secuencias de réplicas en el sur de California y, a partir de ellas, propusieron una tabla de ventanas. Estas fórmulas son curvas ajustadas a esa tabla (van Stiphout et al., 2012). Como son empíricas, el script también prueba ventanas de la mitad y del doble de tamaño (sección 5 del resultado).

**Nuestra variante.** El método estándar también quita los *premonitores*: los sismos chicos que llegan antes de uno grande. Pero para saber que un sismo es premonitor hay que mirar el futuro, y eso filtraría información del test. Por eso solo quitamos réplicas.

En el código: `quitar_replicas()`.

## 4. La ley de Gutenberg-Richter: por qué los sismos grandes son tan raros

**Qué dice.** Si N(≥M) es el número de sismos por año con magnitud M o más:

    log₁₀ N(≥M) = a − b·M

En casi todo el mundo b sale cerca de 1: por cada unidad de magnitud hay unas 10 veces menos sismos. En `ciudades/figuras/1_gutenberg_richter.png` es la recta (el eje vertical es logarítmico).

**En probabilidad.** Si tomas un sismo con M ≥ Mc, la probabilidad de que su magnitud sea al menos m es

    P(M ≥ m | M ≥ Mc) = 10^(−b·(m − Mc))

Es una **distribución exponencial**: cada décima extra de magnitud deja pasar la misma fracción de los sismos. Con b = 1.15 esa fracción es 10^(−0.115) ≈ 77%.

**El truco que hace funcionar todo: el adelgazamiento.** Si los sismos llegan como un Poisson de ritmo λ y cada uno, por su cuenta, es "grande" con probabilidad q, entonces los sismos grandes también llegan como un Poisson, de ritmo λ·q. Con q = 10^(−b·(7 − Mc)):

    λ₇ = λ · 10^(−b·(7 − Mc))

Así, con los muchos sismos medianos estimamos λ y b, y con ellos el ritmo de los M≥7, que son tan pocos que no se pueden contar directamente.

**El riesgo: es una extrapolación.** Supone que la recta sigue igual hasta M7 y M8. En tu figura, los dos sismos más grandes (Lima 1974 y Pisco 2007) quedan **por encima** de la recta. Con solo dos sismos no se puede saber si es azar o si los grandes siguen otra regla (la idea del "sismo característico").

En el código: `tasa_m()`.

## 5. Estimar b: el parámetro con el score más alto (Aki, 1965)

En el curso, el **score** de un valor del parámetro es el log de la verosimilitud: qué tan probables hace ese valor a tus datos. El mejor valor es el de score más alto. Aquí no hace falta ir subiendo el score paso a paso, porque hay una fórmula.

Sea x = M − M₀ lo que cada sismo supera a la magnitud mínima M₀. Si las x siguen una exponencial de parámetro β:

    score(β) = log L(β) = n·log β − β·S      (S = suma de todas las x)

Para encontrar el máximo, se deriva e iguala a cero: n/β − S = 0, así que β = n/S = 1 / promedio(x). Da igual usar log₁₀ o log natural, porque el máximo queda en el mismo lugar. Como β = b·ln 10:

    b = log₁₀(e) / (promedio(M) − M₀)

**¿Por qué M₀ = Mc − 0.05?** Es la corrección de Utsu. Las magnitudes vienen redondeadas a 0.1: un sismo anotado como 5.1 en realidad está entre 5.05 y 5.15. Por eso la exponencial empieza en el borde de abajo de la primera barra.

**¿Qué tan preciso es?** El error de b es más o menos b/√n. Con tu b ≈ 1.17 y los 150 sismos de 1973–2000, eso da ±0.1. Y pesa mucho: λ₇ depende de 10^(−b·1.9), así que un error de 0.1 en b cambia el ritmo de los M≥7 en un factor de 10^0.19 ≈ 1.5. `python3 ciudades/analisis.py --revisar` lo comprueba con 2000 catálogos **simulados** (no son datos reales) con b = 1 y 150 sismos: b sale con ±0.08, justo lo que da 1/√150.

En el código: `ajustar()`.

## 6. La magnitud de completitud (Mc)

**Qué es.** El catálogo no registra todos los sismos chicos: se le escapan los que ocurren lejos de los sismógrafos, sobre todo en los años 70. Si haces un histograma de magnitudes, los conteos suben hacia las magnitudes chicas hasta un pico y luego bajan. **Debajo del pico faltan sismos; no es que haya menos.** En la figura 1 se ve como la parte plana a la izquierda de 5.0.

**Cómo se elige.** Con el método de máxima curvatura: Mc = la barra más alta del histograma + 0.2. El +0.2 corrige que el pico suele quedar un poco bajo (Woessner y Wiemer, 2005). En tus datos, **Mc = 5.1**.

**Por qué importa.** Si usas magnitudes debajo de Mc, faltan sismos chicos, el promedio de magnitudes sube y b sale más bajo. Con un b más bajo, el modelo predice más sismos grandes de los que debería.

En el código: `mc_maxc()`.

## 7. Tipos de magnitud: de mb a Mw (Scordilis, 2006)

**El problema.** Hay varias escalas de magnitud:
- **mb** usa ondas cortas y se "satura": por encima de ~6 casi deja de crecer, aunque el sismo sea mucho más grande.
- **Mw** mide el tamaño físico de la ruptura y no se satura.

El USGS usa mb para la mayoría de los sismos medianos (sobre todo los antiguos) y Mw para los grandes. Mezclarlas es como mezclar medidas en unidades distintas. En tus datos hay un ejemplo de saturación: el terremoto de Lima de 1974 figura como Ms 7.6, aunque suele citarse como de magnitud ~8.

**La conversión.** Son rectas ajustadas con miles de sismos que tienen las dos medidas:

    Mw = 0.85·mb + 1.03    (mb entre 3.5 y 6.2)
    Mw = 0.67·Ms + 2.07    (Ms entre 3.0 y 6.1)
    Mw = 0.99·Ms + 0.08    (Ms entre 6.2 y 8.2)

**Su efecto.** Como la pendiente es 0.85, la conversión junta las magnitudes: dos sismos que difieren 1 en mb difieren solo 0.85 en Mw. Con las magnitudes más juntas, el promedio de (M − M₀) baja y, por la fórmula de la sección 5, b sube (hasta 1/0.85 ≈ 1.18 veces). Eso ayuda a explicar por qué tu b ≈ 1.15–1.17 sale mayor que el típico 1. Es la decisión que más mueve el resultado: sin convertir, P(M≥7 en 10 años) sube de 28% a 36%. Además, es una fórmula global, no hecha para el Perú.

En el código: `cargar()`.

## 8. ¿Qué tan seguros estamos? Bayes y simulación

No conocemos λ ni b exactamente: solo tenemos datos. Por el teorema de Bayes:

    P(parámetro | datos) ∝ P(datos | parámetro) · P(parámetro)

Usamos un *prior plano*: al inicio, todos los valores son igual de creíbles. Entonces la posterior es proporcional a la verosimilitud.
- **Para λ**, con n sismos en T años, la posterior es proporcional a λⁿ·e^(−λT). Esa curva tiene nombre: es una distribución **Gamma**, centrada cerca de n/T y con un ancho de más o menos √n/T.
- **Para β** (y por lo tanto para b), la cuenta es la misma, con S en lugar de T.

**Monte Carlo.** El script saca al azar 20 000 pares (λ, b) de esas curvas y calcula P(M≥7) para cada par. Luego reporta la mediana y los percentiles 5 y 95, que forman **el intervalo de 90%**. Así la incertidumbre de los parámetros pasa al resultado final.

En el código: `muestras()` y `resumen()`.

## 9. El modelo B: sumar dos procesos de Poisson

Supón que los sismos someros llegan como un Poisson de ritmo λ₁ y los profundos como otro Poisson, independiente, de ritmo λ₂. Juntos forman un Poisson de ritmo λ₁ + λ₂: es la **superposición**. Cada grupo tiene su propio b:

    λ₇ = λ_someros · 10^(−b_someros·(7 − Mc)) + λ_profundos · 10^(−b_profundos·(7 − Mc))

En tus datos los dos b salieron casi iguales (1.18 y 1.14), así que los dos grupos predicen casi la misma proporción de sismos grandes.

## 10. La validación: el score con datos que el modelo no vio

Ajustamos b con los datos de 1973–2000 y calculamos el score de las magnitudes de 2001–2010. Como el modelo no vio esos datos, un modelo con más parámetros no puede ganar "memorizando".

Con las magnitudes redondeadas a 0.1, la probabilidad de que un sismo caiga k barras por encima de Mc es

    P(k) = (1 − e^(−β·0.1)) · e^(−β·0.1·k)

El score es la suma de log₁₀ P(k) sobre todos los sismos de validación.

En tus datos: **A = −42.42 y B = −42.49**. Con la regla del análisis (gana el score más alto), el pronóstico usa A. Pero la diferencia es mínima: la verosimilitud de A es apenas 10^0.07 ≈ 1.2 veces la de B, así que estos datos casi no distinguen entre los dos modelos.

En el código: `score_validacion()`.

## 11. El N-test: ¿cuadra el número de sismos?

Es el test que usa CSEP, un proyecto internacional que evalúa pronósticos de sismos (Zechar et al., 2010). El modelo espera N_fore sismos en un periodo y ocurren N_obs. Con X ~ Poisson(N_fore):

    δ₁ = P(X ≥ N_obs)    ¿hubo demasiados sismos?
    δ₂ = P(X ≤ N_obs)    ¿hubo muy pocos?

Si alguno de los dos es menor que 0.025, el modelo falla. Es un test al 5%, repartido entre los dos lados.

En la validación (2001–2010):
- **M≥5.1:** esperaba 53.6 y hubo 41. Pasa, pero por poco (δ₂ = 0.05): hubo menos sismos medianos de lo esperado. En la figura 2 también se ve que el ritmo baja un poco con los años. Puede ser algo real o un cambio en cómo se midieron las magnitudes.
- **M≥6:** esperaba 4.8 y hubo 4. Pasa.
- **M≥7:** esperaba 0.3 y hubo 1 (Pisco 2007). Pasa.

Cuando abras el test bloqueado, se hace lo mismo con 2011–2026.

En el código: `n_test()` y `reporte_n()`.

## 12. Lo que el modelo puede decir y lo que no

**Lo que puede decir.** Con los datos de 1973–2010:
- Los sismos principales M≥5.1 se comportan como un proceso sin memoria: el índice de dispersión es 1.15 y las esperas son exponenciales.
- La ley de Gutenberg-Richter predice bien cuántos sismos M≥6 y M≥7 hubo en la validación.

**Lo que no puede decir.** Si los sismos de magnitud 8 tienen memoria.
- La física dice que la energía se acumula: el GPS muestra que las placas están "trabadas" frente a Lima. Eso sugeriría usar modelos con memoria para los sismos más grandes.
- Pero cuando se pusieron a prueba pronósticos basados en esa idea (la "brecha sísmica"), no le ganaron a un Poisson (Kagan y Jackson, 1991; Rong et al., 2003).
- Con solo dos sismos principales M≥7 en 38 años, tus datos no pueden decidir entre las dos ideas.

## 13. Limitaciones (para la sección "How sure are you?")

- **Extrapolación:** prolongamos la recta hasta M7 y M8, y los dos sismos grandes quedan por encima de ella.
- **Conversión de magnitudes:** pasar de mb a Mw es la decisión que más mueve el resultado, y la fórmula es global, no hecha para el Perú.
- **Ritmo constante:** el modelo lo supone, pero en la validación hubo menos sismos medianos de lo esperado.
- **El círculo:** 300 km alrededor de Lima mezcla sismos de la costa y de la sierra, y la distancia se mide desde el epicentro.
- **Réplicas:** solo quitamos réplicas, no premonitores.
- **El test KS:** usa la media estimada con los mismos datos, así que su p sale algo alto (es un test conservador).

## 14. ¿Y si usamos todo el Perú?

Con todo el Perú, la pregunta cambia: ya no es "cerca de Lima", sino "en algún lugar del Perú". Más área significa más sismos, y eso ayuda en unas cosas y no en otras.

**Lo que mejora.**
- **Precisión:** el error de b es más o menos b/√n, así que con muchos más sismos el intervalo se angosta.
- **La extrapolación se puede revisar:** en el círculo de Lima hubo solo dos sismos principales M≥7, y con dos no se puede saber si la recta de Gutenberg-Richter acierta con los grandes. En todo el Perú hay más casos, así que el N-test de M≥7 tiene más poder para detectar si la recta falla.

**Lo que no mejora: la memoria de una zona.** Si sumas muchas zonas independientes, cada una con su propio "reloj", el total se parece cada vez más a un Poisson, aunque ninguna zona lo sea. Es la misma idea de la sección 1: muchas fuentes raras e independientes suman un Poisson (en libros avanzados se llama teorema de Palm-Khintchine). Por eso, que el Perú entero se vea "sin memoria" no prueba que Lima no "deba" nada. Para eso harían falta siglos de historia de la misma zona, no más área.

**Lo nuevo que hay que vigilar.**
- **Zonas distintas, un solo b:** se mezclan la fosa frente a la costa y los sismos profundos bajo los Andes y la selva. El modelo B (por profundidad) separa una parte de eso.
- **Mc por zona:** donde hay menos sismógrafos (la selva remota), se escapan más sismos chicos.
- **Pruebas más exigentes:** con muchos más datos, el índice de dispersión y el test KS detectan desvíos pequeños del Poisson (por ejemplo, réplicas que el método no quitó) que en Lima pasaban desapercibidos.
- **El borde:** la descarga es un rectángulo que incluye partes de los países vecinos. Para quedarse con el Perú se usa la columna `place` del USGS, que dice "Peru". Cerca de las fronteras, el USGS a veces nombra un pueblo del país vecino.

## Referencias

La lista completa, con DOI, está en [SOURCES.md](SOURCES.md).
