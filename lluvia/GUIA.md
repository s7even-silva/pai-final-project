# Guía para escribir el código

El código lo escribes tú. Aquí están los pasos, las fórmulas y algunas pistas de pandas y numpy.

- **Dónde:** en un solo archivo, `lluvia/analisis.py`. Las figuras van en `lluvia/figuras/`.
- **Cómo correrlo:** desde la carpeta del proyecto, con `python3 lluvia/analisis.py`. Córrelo después de cada paso y revisa lo que imprime.
- **Librerías:** numpy, pandas y matplotlib, que ya están instaladas. Los modelos los escribes con numpy; así ves cómo aprenden.
- **Regla del test:** al inicio del archivo pon `ABRIR_TEST = False`. Mientras sea `False`, no se calcula nada del test. Lo cambias a `True` una sola vez, al final, y después ya no tocas el modelo.
- **Ojo:** `d.tail()` y cualquier gráfico de toda la serie muestran días del test. Para mirar los datos, usa `d.head()`.

## Paso 1. Leer los datos

- Usa `pd.read_csv("lluvia/tingo_maria.csv", skiprows=3, parse_dates=["time"])`. Las 3 primeras líneas describen la ubicación; no son datos.
- Ponles nombres cortos a las columnas, por ejemplo `d.columns = ["fecha", "lluvia", "humedad", "presion", "tmax", "tmin"]`.
- **Revisa:** deben salir 17 155 filas y 6 columnas.

## Paso 2. Lo que quieres predecir: ¿llueve mañana?

- `y` vale 1 si mañana llueve 1 mm o más, y 0 si no.
- `d.lluvia.shift(-1)` pone en cada fila la lluvia de la fila siguiente, o sea la de mañana.
- La última fila no tiene mañana, así que bórrala.

## Paso 3. Lo que el modelo sabe de hoy (las entradas)

- `llovio_hoy`: 1 si hoy llovió 1 mm o más, 0 si no.
- `lluvia_hoy`: `np.log1p(lluvia)`. El logaritmo achica los días de lluvias enormes para que no dominen.
- `humedad`, `presion`, `tmax` y `tmin`: tal cual.
- El mes: 12 columnas de ceros y unos, con `pd.get_dummies(d.fecha.dt.month, prefix="mes", dtype=float)`. Como cada mes tiene su propio peso, no hace falta un término b aparte.
- El Niño (`oni`):
  - Lee `lluvia/oni.txt` con `pd.read_csv("lluvia/oni.txt", sep=r"\s+")`. La columna `ANOM` es el índice.
  - Cada fila es una estación de 3 meses. DJF está centrada en enero (mes 1), JFM en febrero (2), y así hasta NDJ, centrada en diciembre (12). `YR` es el año del mes central.
  - **A cada día le toca la estación centrada 2 meses antes:** a un día de marzo, la de enero. Es la última que ya estaba publicada ese día, así que el modelo no usa información del futuro.
  - Pista: convierte año y mes en un solo número, año·12 + mes. Así, "2 meses antes" es restar 2. Arma ese número en las dos tablas y únelas con `merge`.
- **Revisa:** ninguna entrada debe tener valores vacíos (`.isna().sum()`).

## Paso 4. Separar por fechas

Separa según la fecha del día que predices, o sea la de mañana: `d.fecha + pd.Timedelta(days=1)`.

- Entrenamiento: mañana cae entre el 1980-01-02 y el 2018-12-31.
- Validación: mañana cae entre el 2019-01-01 y el 2022-12-31.
- Test bloqueado: mañana cae entre el 2023-01-01 y el 2026-12-19.
- **Revisa:** deben salir 14 244, 1 461 y 1 449 filas.

Después, estandariza `lluvia_hoy`, `humedad`, `presion`, `tmax`, `tmin` y `oni`: a cada una réstale su promedio y divídela entre su desviación estándar, **calculados solo con el entrenamiento**. Las columnas de ceros y unos se quedan igual. Sin esto, el descenso de gradiente avanza muy lento.

## Paso 5. El score y las dos referencias

- El score es el del curso: `score = Σ [ y·log10(p) + (1 − y)·log10(1 − p) ]`. Más alto es mejor. Si te sale −inf, recorta p con `np.clip(p, 1e-9, 1 - 1e-9)`.
- Referencia 1, "siempre el promedio": p es la fracción de días con lluvia en el entrenamiento, la misma para todos los días.
- Referencia 2, "solo mirar si hoy llovió": usa dos números sacados del entrenamiento.
  - Entre los días en que hoy llovió, la fracción en que mañana llueve.
  - Lo mismo entre los días en que hoy no llovió.
- Calcula el score de las dos referencias en validación.
- **Tus predicciones 1 y 2 son justo estos números.** Imprímelos y compáralos con lo que escribiste.

## Paso 6. Regresión logística

- Modelo: p = σ(X·w), con σ(z) = 1 / (1 + e^(−z)).
- Empieza con w = 0 y repite esto unas 3000 veces, con lr = 0.5:
  - p = σ(X·w)
  - w ← w + lr · Xᵀ(y − p) / n, donde n es el número de días de entrenamiento.
- Xᵀ(y − p) / n indica hacia dónde sube el score. Es el mismo "subir a pasitos" que viste con la b de los sismos.
- **Revisa:** imprime el score de entrenamiento cada 500 pasos. Debe subir y luego quedarse quieto.
- Entrena dos versiones, una con `oni` y otra sin `oni`, y compara sus scores en validación. Esa es tu pregunta de El Niño.
- Imprime cada peso junto al nombre de su entrada, de mayor a menor sin importar el signo. Así ves qué factor pesa más. Un gráfico de barras de los pesos queda bien en el video.

## Paso 7. Red neuronal pequeña (8 neuronas)

- Modelo: h = tanh(X·W₁ + b₁), con 8 neuronas, y luego p = σ(h·w₂ + b₂).
- Empieza con W₁ y w₂ al azar y pequeños: `rng = np.random.default_rng(0)` y `rng.normal(0, 0.5, tamaño)`. b₁ y b₂ empiezan en 0.
- Repite esto unas 5000 veces, con lr = 0.5:
  - Hacia adelante: calcula h y p.
  - d = y − p
  - Pendientes de la salida: hᵀ·d / n para w₂, y el promedio de d para b₂.
  - Lleva el error a la capa oculta: dh = (d como columna por w₂ como fila, con `np.outer`) × (1 − h²). La derivada de tanh es 1 − tanh².
  - Pendientes de la capa oculta: Xᵀ·dh / n para W₁, y el promedio de dh por columna para b₁.
  - Suma lr × cada pendiente a su parámetro.
- **Revisa:** el score de entrenamiento debe subir. Mira también el de validación cada 500 pasos. Si el de validación baja mientras el de entrenamiento sigue subiendo, la red está memorizando: usa menos pasos.
- Igual que con la logística, entrena una versión con `oni` y otra sin `oni`.

## Paso 8. Elegir el ganador y abrir el test (una sola vez)

- Imprime una tabla con el score en validación de los 6 modelos (2 referencias, 2 logísticas y 2 redes). Gana el más alto.
- Solo si `ABRIR_TEST = True`, calcula el score en test de los 6 modelos y el average gap del ganador.
- **Average gap:** usa la definición exacta de la lección. La usual es esta:
  - Agrupa los días del test según la probabilidad que dio el modelo: 0–10%, 10–20%, …, 90–100%.
  - En cada grupo, la brecha es |probabilidad promedio que dio el modelo − fracción de días en que llovió|.
  - El average gap es el promedio de las brechas, pesado por cuántos días tiene cada grupo.
- **¿Calibrated, overconfident o underconfident?**
  - Si en los grupos altos llueve menos de lo que dijo el modelo y en los bajos llueve más, se pasó de extremo: está overconfident.
  - Si pasa al revés, se quedó corto: está underconfident.
  - Si las brechas son chicas, está calibrated.
- Figura: por grupo, la probabilidad que dio el modelo contra la fracción real, con la diagonal como referencia. Guárdala en `lluvia/figuras/`.

## Mientras programas

- Haz commit cada vez que un paso funcione.
- Si algo falla o quieres que revise un paso, dime "revisa el paso N".
