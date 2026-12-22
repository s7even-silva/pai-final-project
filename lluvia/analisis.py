
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ABRIR_TEST = False

os.makedirs("lluvia/figuras", exist_ok=True)

# Paso 1
d = pd.read_csv(
    "lluvia/tingo_maria.csv",
    skiprows=3,
    parse_dates=["time"]
)

d.columns = ["fecha", "lluvia", "humedad", "presion", "tmax", "tmin"]

print("Datos:", d.shape)
print(d.head())

# Paso 2
d["y"] = (d["lluvia"].shift(-1) >= 1).astype(float)
d = d.iloc[:-1].copy()

# Paso 3
d["llovio_hoy"] = (d["lluvia"] >= 1).astype(float)
d["lluvia_hoy"] = np.log1p(d["lluvia"])

variables = [
    "llovio_hoy", "lluvia_hoy",
    "humedad", "presion", "tmax", "tmin"
]

meses = pd.get_dummies(
    d["fecha"].dt.month,
    prefix="mes",
    dtype=float
)

meses = meses.reindex(
    columns=[f"mes_{i}" for i in range(1, 13)],
    fill_value=0.0
)

d = pd.concat([d, meses], axis=1)
columnas_mes = list(meses.columns)

oni = pd.read_csv("lluvia/oni.txt", sep=r"\s+")

mes_central = {
    "DJF": 1, "JFM": 2, "FMA": 3,
    "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9,
    "SON": 10, "OND": 11, "NDJ": 12
}

oni["mes"] = oni["SEAS"].map(mes_central)
oni["clave_oni"] = oni["YR"] * 12 + oni["mes"]
oni = oni[["clave_oni", "ANOM"]].rename(columns={"ANOM": "oni"})

d["clave_oni"] = (
    d["fecha"].dt.year * 12
    + d["fecha"].dt.month - 2
)

d = d.merge(oni, on="clave_oni", how="left", validate="many_to_one")

columnas_entrada = variables + columnas_mes + ["oni"]

print("\nValores vacíos:")
print(d[columnas_entrada].isna().sum())

assert d[columnas_entrada].notna().all().all()

# Paso 4
d["fecha_objetivo"] = d["fecha"] + pd.Timedelta(days=1)

entrenamiento = (
    (d["fecha_objetivo"] >= "1980-01-02")
    & (d["fecha_objetivo"] <= "2018-12-31")
)

validacion = (
    (d["fecha_objetivo"] >= "2019-01-01")
    & (d["fecha_objetivo"] <= "2022-12-31")
)

test = (
    (d["fecha_objetivo"] >= "2023-01-01")
    & (d["fecha_objetivo"] <= "2026-12-19")
)

train = d.loc[entrenamiento].copy()
val = d.loc[validacion].copy()

print("\nFilas:")
print("Entrenamiento:", len(train))
print("Validación:", len(val))
print("Test:", int(test.sum()))

assert len(train) == 14244
assert len(val) == 1461
assert int(test.sum()) == 1449

continuas = [
    "lluvia_hoy", "humedad", "presion",
    "tmax", "tmin", "oni"
]

medias = train[continuas].mean()
desviaciones = train[continuas].std()

assert (desviaciones > 0).all()

train[continuas] = (train[continuas] - medias) / desviaciones
val[continuas] = (val[continuas] - medias) / desviaciones

columnas_con_oni = variables + columnas_mes + ["oni"]
columnas_sin_oni = variables + columnas_mes

X_train = train[columnas_con_oni].to_numpy(dtype=float)
X_val = val[columnas_con_oni].to_numpy(dtype=float)

X_train_sin = train[columnas_sin_oni].to_numpy(dtype=float)
X_val_sin = val[columnas_sin_oni].to_numpy(dtype=float)

y_train = train["y"].to_numpy(dtype=float)
y_val = val["y"].to_numpy(dtype=float)

# Paso 5
def sigmoid(z):
    z = np.clip(z, -500, 500)
    return 1 / (1 + np.exp(-z))


def calcular_score(y, p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return np.sum(
        y * np.log10(p) + (1 - y) * np.log10(1 - p)
    )


promedio_lluvia = y_train.mean()

pred_ref1 = np.full(len(y_val), promedio_lluvia)
score_ref1 = calcular_score(y_val, pred_ref1)

llovio_train = train["llovio_hoy"].to_numpy()

p_si_llovio = y_train[llovio_train == 1].mean()
p_no_llovio = y_train[llovio_train == 0].mean()

llovio_val = val["llovio_hoy"].to_numpy()

pred_ref2 = np.where(
    llovio_val == 1,
    p_si_llovio,
    p_no_llovio
)

score_ref2 = calcular_score(y_val, pred_ref2)

print("\nReferencias:")
print("Predicción 1:", promedio_lluvia)
print("Predicción 2 si llovió:", p_si_llovio)
print("Predicción 2 si no llovió:", p_no_llovio)
print("Score 1:", score_ref1)
print("Score 2:", score_ref2)

# Paso 6
def entrenar_logistica(X, y, nombre, pasos=3000, lr=0.5):
    n, cantidad_variables = X.shape
    w = np.zeros(cantidad_variables)

    for paso in range(1, pasos + 1):
        p = sigmoid(X @ w)
        gradiente = X.T @ (y - p) / n
        w += lr * gradiente

        if paso % 500 == 0:
            score = calcular_score(y, sigmoid(X @ w))
            print(nombre, paso, score)

    return w


w_log_oni = entrenar_logistica(X_train, y_train, "Logística con ONI")
w_log_sin = entrenar_logistica(X_train_sin, y_train, "Logística sin ONI")

pred_log_oni = sigmoid(X_val @ w_log_oni)
pred_log_sin = sigmoid(X_val_sin @ w_log_sin)

score_log_oni = calcular_score(y_val, pred_log_oni)
score_log_sin = calcular_score(y_val, pred_log_sin)

print("\nLogística:")
print("Con ONI:", score_log_oni)
print("Sin ONI:", score_log_sin)

for nombre, peso in sorted(
    zip(columnas_con_oni, w_log_oni),
    key=lambda x: abs(x[1]),
    reverse=True
):
    print(nombre, peso)

pesos = sorted(
    zip(columnas_con_oni, w_log_oni),
    key=lambda x: abs(x[1]),
    reverse=True
)

plt.figure(figsize=(10, 6))
plt.barh(
    [x[0] for x in pesos[::-1]],
    [x[1] for x in pesos[::-1]]
)
plt.axvline(0, color="black", linewidth=0.8)
plt.xlabel("Peso")
plt.title("Pesos de la regresión logística")
plt.tight_layout()
plt.savefig("lluvia/figuras/pesos_logistica.png")
plt.close()

# Paso 7
def entrenar_red(X, y, nombre, pasos=5000, lr=0.5):
    n, cantidad_variables = X.shape
    rng = np.random.default_rng(0)

    W1 = rng.normal(0, 0.5, size=(cantidad_variables, 8))
    b1 = np.zeros(8)
    w2 = rng.normal(0, 0.5, size=8)
    b2 = 0.0

    for paso in range(1, pasos + 1):
        h = np.tanh(X @ W1 + b1)
        p = sigmoid(h @ w2 + b2)

        d = y - p

        grad_w2 = h.T @ d / n
        grad_b2 = np.mean(d)

        dh = np.outer(d, w2) * (1 - h ** 2)

        grad_W1 = X.T @ dh / n
        grad_b1 = np.mean(dh, axis=0)

        w2 += lr * grad_w2
        b2 += lr * grad_b2
        W1 += lr * grad_W1
        b1 += lr * grad_b1

        if paso % 500 == 0:
            score = calcular_score(
                y,
                sigmoid(np.tanh(X @ W1 + b1) @ w2 + b2)
            )
            print(nombre, paso, score)

    return W1, b1, w2, b2


def predecir_red(X, modelo):
    W1, b1, w2, b2 = modelo
    h = np.tanh(X @ W1 + b1)
    return sigmoid(h @ w2 + b2)


red_oni = entrenar_red(X_train, y_train, "Red con ONI")
red_sin = entrenar_red(X_train_sin, y_train, "Red sin ONI")

pred_red_oni = predecir_red(X_val, red_oni)
pred_red_sin = predecir_red(X_val_sin, red_sin)

score_red_oni = calcular_score(y_val, pred_red_oni)
score_red_sin = calcular_score(y_val, pred_red_sin)

print("\nRed neuronal:")
print("Con ONI:", score_red_oni)
print("Sin ONI:", score_red_sin)

# Paso 8
resultados = {
    "Referencia 1": score_ref1,
    "Referencia 2": score_ref2,
    "Logística con ONI": score_log_oni,
    "Logística sin ONI": score_log_sin,
    "Red neuronal con ONI": score_red_oni,
    "Red neuronal sin ONI": score_red_sin
}

tabla = pd.DataFrame(
    list(resultados.items()),
    columns=["Modelo", "Score"]
).sort_values("Score", ascending=False)

print("\nResultados:")
print(tabla.to_string(index=False))

ganador = tabla.iloc[0]["Modelo"]
print("\nGanador:", ganador)


def calcular_average_gap(y, p):
    grupos = np.minimum((p * 10).astype(int), 9)

    brechas = []
    cantidades = []

    for i in range(10):
        mascara = grupos == i

        if mascara.sum() == 0:
            continue

        predicha = p[mascara].mean()
        real = y[mascara].mean()
        brecha = abs(predicha - real)

        brechas.append(brecha)
        cantidades.append(mascara.sum())

        print(
            f"{i * 10}-{(i + 1) * 10}%:",
            f"Predicha={predicha:.4f}",
            f"Real={real:.4f}",
            f"Brecha={brecha:.4f}"
        )

    return np.average(brechas, weights=cantidades)


def grafico_calibracion(y, p):
    grupos = np.minimum((p * 10).astype(int), 9)

    predicha = []
    real = []

    for i in range(10):
        mascara = grupos == i

        if mascara.sum() > 0:
            predicha.append(p[mascara].mean())
            real.append(y[mascara].mean())

    plt.figure(figsize=(7, 7))
    plt.plot([0, 1], [0, 1], "--", color="gray")
    plt.plot(predicha, real, "o-")

    plt.xlabel("Probabilidad predicha")
    plt.ylabel("Frecuencia real")
    plt.title("Curva de calibración")

    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig("lluvia/figuras/calibracion_ganador.png")
    plt.close()


if ABRIR_TEST:
    test_df = d.loc[test].copy()

    test_df[continuas] = (
        test_df[continuas] - medias
    ) / desviaciones

    X_test = test_df[columnas_con_oni].to_numpy(dtype=float)
    X_test_sin = test_df[columnas_sin_oni].to_numpy(dtype=float)
    y_test = test_df["y"].to_numpy(dtype=float)

    predicciones_test = {
        "Referencia 1": np.full(len(y_test), promedio_lluvia),
        "Referencia 2": np.where(
            test_df["llovio_hoy"].to_numpy() == 1,
            p_si_llovio,
            p_no_llovio
        ),
        "Logística con ONI": sigmoid(X_test @ w_log_oni),
        "Logística sin ONI": sigmoid(X_test_sin @ w_log_sin),
        "Red neuronal con ONI": predecir_red(X_test, red_oni),
        "Red neuronal sin ONI": predecir_red(X_test_sin, red_sin)
    }

    print("\nScores en test:")

    for nombre, pred in predicciones_test.items():
        print(nombre, calcular_score(y_test, pred))

    pred_ganador = predicciones_test[ganador]

    average_gap = calcular_average_gap(y_test, pred_ganador)

    print("\nAverage gap:", average_gap)

    grafico_calibracion(y_test, pred_ganador)

else:
    print("\nTest bloqueado.")
