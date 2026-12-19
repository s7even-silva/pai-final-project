"""¿Lima "debe" un terremoto? Pronóstico con un proceso de Poisson y la ley de Gutenberg-Richter.

Uso (desde esta carpeta):
  python3 analisis.py               entrena (1973-2000), valida (2001-2010) y pronostica con datos hasta 2010
  python3 analisis.py --revisar     pruebas del código y simulación: ¿alcanzan los datos?
  python3 analisis.py --abrir-test  abre el test bloqueado (2011-2026). Hazlo UNA sola vez, al final.

Datos: catálogo del USGS (ComCat), sismos M>=4.5 a menos de 300 km de cada ciudad (archivos sismos_*.csv).
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

AQUI = Path(__file__).resolve().parent
FIGURAS = AQUI / "figuras"
CIUDADES = {"lima": "Lima", "arequipa": "Arequipa", "trujillo": "Trujillo", "tingomaria": "Tingo María"}
INICIO, FIN_TRAIN, FIN_VAL, FIN = (pd.Timestamp(f, tz="UTC") for f in ("1973-01-01", "2001-01-01", "2011-01-01", "2026-12-17"))
DM = 0.1  # las magnitudes vienen redondeadas a 0.1
M_OBJ = 7.0  # la pregunta: sismos de magnitud 7 o más
CORTE_PROF = 60  # km: someros (contacto entre placas y corteza) vs profundos (dentro de la placa)
HORIZONTES = (10, 30, 50)
PREDICCION_10 = 0.90  # tu predicción en prediccion.md para 10 años
N_MC = 20_000  # muestras de Monte Carlo
RNG = np.random.default_rng(2026)


# ---------- Datos ----------

def cargar(ciudad, convertir=True):
    d = pd.read_csv(AQUI / f"sismos_{ciudad}.csv", parse_dates=["time"])
    d = d[d.type == "earthquake"].sort_values("time", ignore_index=True)
    m, tipo = d.mag.to_numpy(float), d.magType.str.lower().to_numpy()
    if convertir:  # Scordilis (2006): mb y Ms a Mw. Los tipos Mw (mw, mwb, mwc, mwr, mww) se dejan igual.
        m = np.where(tipo == "mb", 0.85 * m + 1.03, m)
        m = np.where(tipo == "ms", np.where(m <= 6.1, 0.67 * m + 2.07, 0.99 * m + 0.08), m)
        # ponytail: ml y "m" se toman como Mw porque son muy pocos; con más tiempo, usar una relación local
    d["M"] = np.round(m, 1)
    d["t"] = (d.time - INICIO).dt.total_seconds() / (365.25 * 86400)  # años desde 1973
    return d


def entre(cat, t0, t1, mc=-9.0):
    return cat[(cat.time >= t0) & (cat.time < t1) & (cat.M >= mc - 1e-9)]


def anios(t0, t1):
    return (t1 - t0).total_seconds() / (365.25 * 86400)


def distancia_km(lat1, lon1, lat2, lon2):
    p1, p2, dl = np.radians(lat1), np.radians(lat2), np.radians(lon2 - lon1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def quitar_replicas(d, escala=1.0):
    """Gardner y Knopoff (1974): del sismo más grande al más chico, cada sismo principal marca como réplicas
    a los sismos menores que llegan después, dentro de su ventana de distancia y de tiempo."""
    # ponytail: solo réplicas, no premonitores; así un sismo del pasado nunca depende de uno del futuro
    M, t = d.M.to_numpy(), d["t"].to_numpy()
    lat, lon = d.latitude.to_numpy(), d.longitude.to_numpy()
    radio_km = escala * 10 ** (0.1238 * M + 0.983)
    dias = np.where(M >= 6.5, 10 ** (0.032 * M + 2.7389), 10 ** (0.5409 * M - 0.547))
    ventana = escala * dias / 365.25
    replica = np.zeros(len(d), bool)
    for i in np.argsort(-M, kind="stable"):
        if replica[i]:
            continue
        dt = t - t[i]
        replica |= (dt > 0) & (dt <= ventana[i]) & (M <= M[i]) & (distancia_km(lat[i], lon[i], lat, lon) <= radio_km[i])
    return d[~replica]


def mc_maxc(M):
    """Magnitud de completitud: la barra más alta del histograma + 0.2 (máxima curvatura)."""
    valores, conteos = np.unique(M, return_counts=True)
    return round(float(valores[np.argmax(conteos)]) + 0.2, 1)


# ---------- Modelo ----------

def grupos(cat, modelo):
    if modelo == "A":
        return {"todos": cat}
    return {"someros": cat[cat.depth <= CORTE_PROF], "profundos": cat[cat.depth > CORTE_PROF]}


def ajustar(cat, mc, t0, t1):
    """Tasa del proceso de Poisson y b de Gutenberg-Richter (MLE de Aki 1965, con la corrección de Utsu)."""
    x = entre(cat, t0, t1, mc)
    n, T, S = len(x), anios(t0, t1), float((x.M - (mc - DM / 2)).sum())
    return dict(n=n, T=T, S=S, tasa=n / T, b=np.log10(np.e) * n / S)


def muestras(f):
    """Posteriores con prior plano: tasa ~ Gamma(n+1, T) y beta = b·ln(10) ~ Gamma(n+1, S)."""
    tasa = RNG.gamma(f["n"] + 1, 1 / f["T"], N_MC)
    b = RNG.gamma(f["n"] + 1, 1 / f["S"], N_MC) / np.log(10)
    return tasa, b


def tasa_m(cat, mc, t0, t1, modelo, m_obj=M_OBJ):
    """Muestras de la tasa anual de sismos M>=m_obj. En el modelo B se suman los dos grupos (Poisson + Poisson = Poisson)."""
    total = 0.0
    for g in grupos(cat, modelo).values():
        tasa, b = muestras(ajustar(g, mc, t0, t1))
        total = total + tasa * 10 ** (-b * (m_obj - mc))
    return total


def tasa_mle(cat, mc, t0, t1, modelo, m_obj):
    fs = [ajustar(g, mc, t0, t1) for g in grupos(cat, modelo).values()]
    return sum(f["tasa"] * 10 ** (-f["b"] * (m_obj - mc)) for f in fs)


def prob(lam, anios_):
    return 1 - np.exp(-lam * anios_)  # P(al menos uno) en un proceso de Poisson


def resumen(x):
    lo, med, hi = np.percentile(x, [5, 50, 95])
    return f"{med:.0%} [{lo:.0%}-{hi:.0%}]"


# ---------- Pruebas ----------

def chequeo_poisson(cat, mc, t0, t1):
    """Índice de dispersión de los conteos anuales (Poisson = 1) y test KS de que las esperas son exponenciales."""
    x = entre(cat, t0, t1, mc)
    conteos = np.bincount((x.time.dt.year - t0.year).to_numpy(), minlength=t1.year - t0.year)
    esperas = np.diff(x["t"].to_numpy())
    # ponytail: el KS con la media estimada de los mismos datos da p algo altos (test conservador)
    p_ks = stats.kstest(esperas, "expon", args=(0, esperas.mean())).pvalue
    return conteos.var(ddof=1) / conteos.mean(), p_ks


def score_validacion(cat, mc, modelo):
    """Score (log10 de la verosimilitud) de las magnitudes de 2001-2010, dentro de su grupo, con b ajustado en 1973-2000."""
    ll = 0.0
    for g in grupos(cat, modelo).values():
        beta = ajustar(g, mc, INICIO, FIN_TRAIN)["b"] * np.log(10)
        k = np.round((entre(g, FIN_TRAIN, FIN_VAL, mc).M.to_numpy() - mc) / DM)
        ll += float((np.log1p(-np.exp(-beta * DM)) - beta * DM * k).sum())  # exponencial en barras de 0.1
    return ll / np.log(10)


def n_test(n_obs, esperado):
    """N-test de CSEP: ¿el número observado es compatible con un Poisson de media 'esperado'?"""
    d1 = stats.poisson.sf(n_obs - 1, esperado)  # P(X >= n_obs): ¿demasiados sismos?
    d2 = stats.poisson.cdf(n_obs, esperado)  # P(X <= n_obs): ¿muy pocos?
    return d1, d2, min(d1, d2) >= 0.025


def reporte_n(cat, mc, modelo, t_ajuste, t0, t1):
    """Sismos esperados vs observados en [t0, t1), con el modelo ajustado en [1973, t_ajuste)."""
    filas = []
    for m in (mc, 6.0, M_OBJ):
        esp = tasa_mle(cat, mc, INICIO, t_ajuste, modelo, m) * anios(t0, t1)
        obs = len(entre(cat, t0, t1, m))
        d1, d2, pasa = n_test(obs, esp)
        lo, hi = stats.poisson.ppf([0.025, 0.975], esp)
        print(f"M>={m}: esperados {esp:5.1f} [{lo:.0f}-{hi:.0f}], observados {obs:3d} -> "
              f"{'pasa' if pasa else 'FALLA'} (d1 = {d1:.2f}, d2 = {d2:.2f})")
        filas.append((m, esp, obs))
    return filas


def revisar():
    assert abs(10 ** (0.1238 * 6 + 0.983) - 53) < 1  # ventana G-K para M6: ~53 km
    d = pd.DataFrame({"M": [6.0, 5.0, 5.0, 5.0], "t": [10.0, 10.1, 10.1, 13.0],
                      "latitude": [-12.0, -12.1, -15.0, -12.1], "longitude": [-77.0] * 4})
    assert list(quitar_replicas(d).index) == [0, 2, 3], "sale la réplica cercana; quedan el lejano y el tardío"
    assert n_test(10, 10)[2] and not n_test(30, 10)[2]
    # ¿Alcanzan los datos? Simulo 2000 catálogos con b = 1 y el mismo número de sismos que tiene Lima
    lima = cargar("lima")
    limpio, mc = quitar_replicas(lima), mc_maxc(entre(lima, INICIO, FIN_TRAIN).M.to_numpy())
    for etiqueta, t1 in (("1973-2000", FIN_TRAIN), ("1973-2010", FIN_VAL)):
        n = len(entre(limpio, INICIO, t1, mc))
        sims = np.round(mc - DM / 2 + RNG.exponential(1 / np.log(10), (2000, n)), 1)
        b = np.log10(np.e) / (sims.mean(axis=1) - (mc - DM / 2))
        assert abs(b.mean() - 1) < 0.05, b.mean()
        print(f"{etiqueta}, 2000 catálogos simulados con {n} sismos principales M>={mc}: b sale con ±{b.std():.2f}, "
              f"y la tasa de M>=7 puede variar hasta {10 ** (b.std() * (M_OBJ - mc)):.1f} veces")
    print("Todo bien.")


# ---------- Figuras ----------

def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(FIGURAS / nombre, dpi=150)
    plt.close(fig)


def fig_gr(limpio, mc, modelo, t1, periodo):
    fig, ax = plt.subplots(figsize=(6, 4))
    T = anios(INICIO, t1)
    for etiqueta, g in grupos(limpio, modelo).items():
        x = entre(g, INICIO, t1).M.to_numpy()
        ms = np.round(np.arange(x.min(), x.max() + DM / 2, DM), 1)
        ax.semilogy(ms, [(x >= m - 1e-9).sum() / T for m in ms], "o", ms=4, label=f"{etiqueta}: datos")
        f = ajustar(g, mc, INICIO, t1)
        mm = np.linspace(mc, 8.5, 50)
        ax.semilogy(mm, f["tasa"] * 10 ** (-f["b"] * (mm - mc)), "-", label=f"{etiqueta}: modelo, b = {f['b']:.2f}")
    ax.axvline(mc, ls=":", c="gray")
    ax.axvline(M_OBJ, ls="--", c="gray")
    ax.set(xlabel="Magnitud (Mw)", ylabel="Sismos por año con magnitud ≥ M", title=f"Gutenberg-Richter, Lima 300 km ({periodo})")
    ax.legend(fontsize=8)
    guardar(fig, "1_gutenberg_richter.png")


def fig_acumulado(lima, limpio, mc):
    fig, ax = plt.subplots(figsize=(6, 4))
    for etiqueta, cat in (("con réplicas", lima), ("sin réplicas", limpio)):
        x = entre(cat, INICIO, FIN_VAL, mc)
        ax.step(x.time.dt.tz_convert(None), np.arange(1, len(x) + 1), where="post", label=etiqueta)
    ax.set(xlabel="Año", ylabel=f"Sismos acumulados con M ≥ {mc}", title="Las réplicas llegan en racimos (Lima, 1973-2010)")
    ax.legend()
    guardar(fig, "2_acumulado.png")


def fig_pronostico(lam, nombre, periodo):
    h = np.arange(1, 51)
    lo, med, hi = np.percentile(1 - np.exp(-np.outer(lam, h)), [5, 50, 95], axis=0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.fill_between(h, lo, hi, alpha=0.3, label="modelo: intervalo de 90%")
    ax.plot(h, med, label="modelo: mediana")
    ax.plot(10, PREDICCION_10, "r*", ms=14, label="mi predicción (antes de ver los datos)")
    ax.set(xlabel="Años desde hoy", ylabel="P(al menos un sismo M ≥ 7)", ylim=(0, 1), title=f"Lima, 300 km (datos {periodo})")
    ax.legend()
    guardar(fig, nombre)


def fig_ciudades(filas, nombre, periodo):
    lo, med, hi = np.array([p for _, p in filas]).T
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar([c for c, _ in filas], med, yerr=[med - lo, hi - med], capsize=6)
    ax.set(ylabel="P(al menos un M ≥ 7 en 10 años)", ylim=(0, 1), title=f"300 km alrededor de cada ciudad (datos {periodo})")
    guardar(fig, nombre)


def fig_test(esp, obs, mc):
    k = np.arange(stats.poisson.ppf(0.0005, esp), stats.poisson.ppf(0.9995, esp) + 1)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(k, stats.poisson.pmf(k, esp), color="lightgray", label="lo que esperaba el modelo")
    ax.axvline(obs, c="r", lw=2, label=f"lo que pasó: {obs}")
    ax.set(xlabel=f"Sismos principales con M ≥ {mc} en 2011-2026", ylabel="Probabilidad", title="Test bloqueado (N-test)")
    ax.legend()
    guardar(fig, "5_test.png")


# ---------- Análisis ----------

def sensibilidad(lima, limpio, mc, modelo):
    print("\n== 5. Sensibilidad: P(M>=7 en 10 años) si cambio una decisión (datos 1973-2010) ==")
    crudo = cargar("lima", convertir=False)
    variantes = {
        "base": (limpio, mc),
        "sin convertir mb y Ms a Mw": (quitar_replicas(crudo), mc_maxc(entre(crudo, INICIO, FIN_TRAIN).M.to_numpy())),
        "Mc 0.2 más bajo": (limpio, round(mc - 0.2, 1)),
        "Mc 0.2 más alto": (limpio, round(mc + 0.2, 1)),
        "ventana de réplicas x0.5": (quitar_replicas(lima, 0.5), mc),
        "ventana de réplicas x2": (quitar_replicas(lima, 2.0), mc),
    }
    for nombre, (cat, m) in variantes.items():
        print(f"{nombre:28s} (Mc {m}): {resumen(prob(tasa_m(cat, m, INICIO, FIN_VAL, modelo), 10))}")


def ciudades(modelo, t1, nombre, periodo):
    datos = {}
    for c in CIUDADES:
        cat = cargar(c)
        datos[c] = (quitar_replicas(cat), mc_maxc(entre(cat, INICIO, FIN_TRAIN).M.to_numpy()))
    mc_comun = max(m for _, m in datos.values())
    print(f"{'ciudad':12s} sismos/año con M>={mc_comun}   P(M>=7 en 10 años)   Mc propio")
    filas = []
    for c, (limpio, mc) in datos.items():
        tasa, _ = muestras(ajustar(limpio, mc_comun, INICIO, t1))
        P = prob(tasa_m(limpio, mc, INICIO, t1, modelo), 10)
        print(f"{CIUDADES[c]:12s} {np.median(tasa):5.2f} [{np.percentile(tasa, 5):.2f}-{np.percentile(tasa, 95):.2f}]"
              f"       {resumen(P):18s}   {mc}")
        filas.append((CIUDADES[c], np.percentile(P, [5, 50, 95])))
    fig_ciudades(filas, nombre, periodo)


def pronostico(limpio, mc, modelo, t1):
    lam = tasa_m(limpio, mc, INICIO, t1, modelo)
    for h in HORIZONTES:
        print(f"P(al menos un M>=7 a menos de 300 km de Lima en {h} años): {resumen(prob(lam, h))}")
    print(f"(Tu predicción para 10 años era {PREDICCION_10:.0%}.)")
    return lam


def main(abrir_test):
    FIGURAS.mkdir(exist_ok=True)
    lima = cargar("lima")
    limpio = quitar_replicas(lima)
    mc = mc_maxc(entre(lima, INICIO, FIN_TRAIN).M.to_numpy())

    print("== Datos: sismos a menos de 300 km de Lima (USGS), 1973-2010 ==")
    print(f"Sismos M>=4.5: {len(entre(lima, INICIO, FIN_VAL))}; sin réplicas: {len(entre(limpio, INICIO, FIN_VAL))}")
    print(f"Magnitud de completitud Mc (máxima curvatura + 0.2, con 1973-2000): {mc}")
    print(f"Sismos principales con M>={mc}: entrenamiento {len(entre(limpio, INICIO, FIN_TRAIN, mc))}, "
          f"validación {len(entre(limpio, FIN_TRAIN, FIN_VAL, mc))}, prueba [bloqueado]")

    print("\n== 1. ¿Sirve un proceso de Poisson? (1973-2000) ==")
    for etiqueta, cat in (("con réplicas", lima), ("sin réplicas", limpio)):
        disp, p = chequeo_poisson(cat, mc, INICIO, FIN_TRAIN)
        print(f"{etiqueta:13s} índice de dispersión {disp:4.2f} (Poisson = 1); test KS de esperas exponenciales: p = {p:.3f}")

    print("\n== 2. Entrenamiento (1973-2000) ==")
    for m in "AB":
        for etiqueta, g in grupos(limpio, m).items():
            f = ajustar(g, mc, INICIO, FIN_TRAIN)
            _, b = muestras(f)
            print(f"Modelo {m}, {etiqueta:9s}: {f['n']:3d} sismos, {f['tasa']:.2f} por año, "
                  f"b = {f['b']:.2f} [{np.percentile(b, 5):.2f}-{np.percentile(b, 95):.2f}]")

    print("\n== 3. Validación (2001-2010) ==")
    score = {m: score_validacion(limpio, mc, m) for m in "AB"}
    modelo = max(score, key=score.get)
    print(f"Score de las magnitudes (log10 de la verosimilitud, más alto es mejor): "
          f"A = {score['A']:.2f}, B = {score['B']:.2f} -> gana el modelo {modelo}")
    reporte_n(limpio, mc, modelo, FIN_TRAIN, FIN_TRAIN, FIN_VAL)

    print(f"\n== 4. Pronóstico con datos 1973-2010 (modelo {modelo}) ==")
    lam = pronostico(limpio, mc, modelo, FIN_VAL)
    sensibilidad(lima, limpio, mc, modelo)
    print(f"\n== 6. Comparación entre ciudades (datos 1973-2010, modelo {modelo}) ==")
    ciudades(modelo, FIN_VAL, "4_ciudades_hasta2010.png", "1973-2010")

    fig_gr(limpio, mc, modelo, FIN_VAL, "1973-2010")
    fig_acumulado(lima, limpio, mc)
    fig_pronostico(lam, "3_pronostico_hasta2010.png", "1973-2010")
    print(f"\nFiguras en {FIGURAS}")
    if not abrir_test:
        print("El test (2011-2026) sigue bloqueado. Cuando hayas fijado todas tus decisiones: python3 analisis.py --abrir-test")
        return

    print("\n== 7. TEST BLOQUEADO (2011-2026): se abre una sola vez ==")
    filas = reporte_n(limpio, mc, modelo, FIN_VAL, FIN_VAL, FIN)
    fig_test(filas[0][1], filas[0][2], mc)
    print(f"\n== 8. Pronóstico final con todos los datos (1973-2026, modelo {modelo}) ==")
    lam = pronostico(limpio, mc, modelo, FIN)
    grandes = entre(lima, INICIO, FIN, M_OBJ)
    print(f"Último sismo M>=7 a menos de 300 km de Lima: {grandes.time.max().date() if len(grandes) else 'ninguno desde 1973'}")
    fig_pronostico(lam, "3_pronostico_final.png", "1973-2026")
    ciudades(modelo, FIN, "4_ciudades_final.png", "1973-2026")


if __name__ == "__main__":
    if "--revisar" in sys.argv:
        revisar()
    else:
        main(abrir_test="--abrir-test" in sys.argv)
