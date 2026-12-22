# Will it rain tomorrow in Tingo María? Run it from the project folder: python3 rain/analysis.py
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OPEN_TEST = False
KEEP_BEST_ON_VALIDATION = True  # keep the parameters with the best validation score (False: those of the last step)
CHECK_EVERY = 100  # how often training looks at the validation score

# The guesses in prediction.md, written before looking at the data
GUESS_RAINY_SHARE, GUESS_IF_RAINED, GUESS_IF_DRY = 0.20, 0.40, 0.10

os.makedirs("rain/figures", exist_ok=True)

# Every figure is 1920x1080 (16:9) with big text, so it fits the video as it is
plt.rcParams.update({"figure.figsize": (12, 6.75), "savefig.dpi": 160, "font.size": 17})


def save(name):
    plt.tight_layout()
    plt.savefig("rain/figures/" + name)
    plt.close("all")


# Step 1
d = pd.read_csv(
    "rain/tingo_maria.csv",
    skiprows=3,
    parse_dates=["time"]
)

d.columns = ["date", "rain", "humidity", "pressure", "tmax", "tmin"]

# ERA5 arrives about 5 days late, so the last days can be empty: drop them,
# and check that no day is missing in between
d = d.dropna().reset_index(drop=True)
assert (d["date"].diff().dropna() == pd.Timedelta(days=1)).all()

print("Data:", d.shape, "from", d["date"].min().date(), "to", d["date"].max().date())
print(d.head())

# Step 2
d["y"] = (d["rain"].shift(-1) >= 1).astype(float)
d = d.iloc[:-1].copy()

# Step 3
d["rained_today"] = (d["rain"] >= 1).astype(float)
d["rain_today"] = np.log1p(d["rain"])

variables = [
    "rained_today", "rain_today",
    "humidity", "pressure", "tmax", "tmin"
]

months = pd.get_dummies(
    d["date"].dt.month,
    prefix="month",
    dtype=float
)

months = months.reindex(
    columns=[f"month_{i}" for i in range(1, 13)],
    fill_value=0.0
)

d = pd.concat([d, months], axis=1)
month_columns = list(months.columns)

oni = pd.read_csv("rain/oni.txt", sep=r"\s+")

center_month = {
    "DJF": 1, "JFM": 2, "FMA": 3,
    "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9,
    "SON": 10, "OND": 11, "NDJ": 12
}

oni["month"] = oni["SEAS"].map(center_month)
oni["oni_key"] = oni["YR"] * 12 + oni["month"]
oni = oni[["oni_key", "ANOM"]].rename(columns={"ANOM": "oni"})

d["oni_key"] = (
    d["date"].dt.year * 12
    + d["date"].dt.month - 2
)

d = d.merge(oni, on="oni_key", how="left", validate="many_to_one")

input_columns = variables + month_columns + ["oni"]

print("\nMissing values:")
print(d[input_columns].isna().sum())

assert d[input_columns].notna().all().all()

# Step 4
d["target_date"] = d["date"] + pd.Timedelta(days=1)

training = (
    (d["target_date"] >= "1980-01-02")
    & (d["target_date"] <= "2018-12-31")
)

validation = (
    (d["target_date"] >= "2019-01-01")
    & (d["target_date"] <= "2022-12-31")
)

test = (
    (d["target_date"] >= "2023-01-01")
    & (d["target_date"] <= "2026-12-19")
)

train = d.loc[training].copy()
val = d.loc[validation].copy()

print("\nRows:")
print("Training:", len(train))
print("Validation:", len(val))
print("Test:", int(test.sum()))

assert len(train) == 14244
assert len(val) == 1461
assert 1440 <= int(test.sum()) <= 1449  # ERA5 arrives about 5 days late, so the test can end a few days early

continuous = [
    "rain_today", "humidity", "pressure",
    "tmax", "tmin", "oni"
]

means = train[continuous].mean()
stds = train[continuous].std()

assert (stds > 0).all()

train[continuous] = (train[continuous] - means) / stds
val[continuous] = (val[continuous] - means) / stds

columns_with_oni = variables + month_columns + ["oni"]
columns_without_oni = variables + month_columns

X_train = train[columns_with_oni].to_numpy(dtype=float)
X_val = val[columns_with_oni].to_numpy(dtype=float)

X_train_without = train[columns_without_oni].to_numpy(dtype=float)
X_val_without = val[columns_without_oni].to_numpy(dtype=float)

y_train = train["y"].to_numpy(dtype=float)
y_val = val["y"].to_numpy(dtype=float)

# Step 5
def sigmoid(z):
    z = np.clip(z, -500, 500)
    return 1 / (1 + np.exp(-z))


def compute_score(y, p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return np.sum(
        y * np.log10(p) + (1 - y) * np.log10(1 - p)
    )


rain_average = y_train.mean()

pred_ref1 = np.full(len(y_val), rain_average)
score_ref1 = compute_score(y_val, pred_ref1)

rained_train = train["rained_today"].to_numpy()

p_if_rained = y_train[rained_train == 1].mean()
p_if_dry = y_train[rained_train == 0].mean()

rained_val = val["rained_today"].to_numpy()

pred_ref2 = np.where(
    rained_val == 1,
    p_if_rained,
    p_if_dry
)

score_ref2 = compute_score(y_val, pred_ref2)

print("\nReferences:")
print("Prediction 1:", rain_average)
print("Prediction 2 if it rained:", p_if_rained)
print("Prediction 2 if it did not rain:", p_if_dry)
print("Score 1:", score_ref1)
print("Score 2:", score_ref2)

# The guesses against the training data
print(f"\nGuesses: {GUESS_RAINY_SHARE:.0%} of days with rain (80% sure: 10%-40%), "
      f"{GUESS_IF_RAINED:.0%} if it rained today, {GUESS_IF_DRY:.0%} if dry today")
print(f"Training data: {rain_average:.1%}, {p_if_rained:.1%} and {p_if_dry:.1%}")

x = np.arange(3)
bars_guess = plt.bar(x - 0.2, [100 * GUESS_RAINY_SHARE, 100 * GUESS_IF_RAINED, 100 * GUESS_IF_DRY],
                     0.4, label="My guess, before the data", color="tab:gray")
bars_data = plt.bar(x + 0.2, [100 * rain_average, 100 * p_if_rained, 100 * p_if_dry],
                    0.4, label="Data, 1980-2018", color="tab:blue")
plt.bar_label(bars_guess, fmt="%.0f%%")
plt.bar_label(bars_data, fmt="%.0f%%")
plt.xticks(x, ["Days with rain", "Rain tomorrow\nif it rained today", "Rain tomorrow\nif dry today"])
plt.ylabel("Percent")
plt.ylim(0, 100)
plt.legend(loc="upper right")
plt.title("My guesses against the training data")
save("1_guess_vs_data.png")

# Share of days with rain per year (the test years appear only once the test is open)
shown = d[d["date"] < ("2026-12-20" if OPEN_TEST else "2023-01-01")]
per_year = (shown["rain"] >= 1).groupby(shown["date"].dt.year).mean() * 100
period_color = {"Training": "tab:blue", "Validation": "tab:orange", "Test": "tab:red"}
year_period = ["Training" if yr <= 2018 else "Validation" if yr <= 2022 else "Test" for yr in per_year.index]
plt.bar(per_year.index, per_year.to_numpy(), color=[period_color[p] for p in year_period])
for period in dict.fromkeys(year_period):
    plt.bar(0, 0, color=period_color[period], label=period)  # legend entries only
plt.xlim(per_year.index.min() - 1, per_year.index.max() + 1)
plt.ylim(0, 100)
plt.ylabel("% of days with rain (1 mm or more)")
plt.title("Days with rain per year in Tingo María")
plt.legend(loc="lower left")
save("2_rainy_days_per_year.png")

# Does El Niño change the chance of rain? (training years)
phase = pd.cut(d.loc[training, "oni"], [-np.inf, -0.5, 0.5, np.inf],
               labels=["La Niña\n(ONI ≤ −0.5)", "Neutral", "El Niño\n(ONI > 0.5)"])
by_phase = d.loc[training, "y"].groupby(phase, observed=False).agg(["mean", "size"])
bars = plt.bar(by_phase.index.astype(str), 100 * by_phase["mean"], color=["tab:blue", "tab:gray", "tab:red"])
plt.bar_label(bars, labels=[f"{m:.0%}\n({n} days)" for m, n in zip(by_phase["mean"], by_phase["size"])])
plt.ylim(0, 100)
plt.ylabel("% of days followed by rain")
plt.title("Rain tomorrow by El Niño phase, 1980-2018")
save("5_el_nino.png")

# Step 6
def train_logistic(X, y, X_val, y_val, name, steps=3000, lr=0.5):
    n, n_variables = X.shape
    w = np.zeros(n_variables)
    best = (-np.inf, 0, w.copy())  # (validation score, step, parameters)
    curve = []  # (step, training score per day, validation score per day)

    for step in range(1, steps + 1):
        p = sigmoid(X @ w)
        gradient = X.T @ (y - p) / n
        w += lr * gradient

        if step % CHECK_EVERY == 0:  # look at the validation score too
            score = compute_score(y, sigmoid(X @ w))
            score_val = compute_score(y_val, sigmoid(X_val @ w))
            curve.append((step, score / n, score_val / len(y_val)))
            if score_val > best[0] or not KEEP_BEST_ON_VALIDATION:
                best = (score_val, step, w.copy())
            if step % 500 == 0:
                print(name, step, score, "validation:", score_val)

    print(name, "keeps the parameters from step", best[1])
    return best[2], curve  # the curve is for a figure


w_log_oni, curve_log_oni = train_logistic(X_train, y_train, X_val, y_val, "Logistic with ONI")
w_log_without, curve_log_without = train_logistic(X_train_without, y_train, X_val_without, y_val, "Logistic without ONI")

pred_log_oni = sigmoid(X_val @ w_log_oni)
pred_log_without = sigmoid(X_val_without @ w_log_without)

score_log_oni = compute_score(y_val, pred_log_oni)
score_log_without = compute_score(y_val, pred_log_without)

print("\nLogistic:")
print("With ONI:", score_log_oni)
print("Without ONI:", score_log_without)

for name, weight in sorted(
    zip(columns_with_oni, w_log_oni),
    key=lambda x: abs(x[1]),
    reverse=True
):
    print(name, weight)

weights = sorted(
    zip(columns_with_oni, w_log_oni),
    key=lambda x: abs(x[1]),
    reverse=True
)

# Months in gray, the other inputs colored by sign
names = [x[0] for x in weights[::-1]]
values = [x[1] for x in weights[::-1]]
plt.barh(names, values, color=["lightgray" if n.startswith("month_") else "tab:blue" if v > 0 else "tab:red"
                               for n, v in zip(names, values)])
plt.axvline(0, color="black", linewidth=0.8)
plt.yticks(fontsize=12)
plt.xlabel("Weight (positive = more chance of rain tomorrow; inputs are standardized)")
plt.title("What the logistic regression learned")
save("3_logistic_weights.png")

# Step 7
def train_network(X, y, X_val, y_val, name, steps=5000, lr=0.5):
    n, n_variables = X.shape
    rng = np.random.default_rng(0)

    W1 = rng.normal(0, 0.5, size=(n_variables, 8))
    b1 = np.zeros(8)
    w2 = rng.normal(0, 0.5, size=8)
    b2 = 0.0
    best = (-np.inf, 0, None)  # (validation score, step, parameters)
    curve = []

    for step in range(1, steps + 1):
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

        if step % CHECK_EVERY == 0:  # look at the validation score too
            score = compute_score(y, predict_network(X, (W1, b1, w2, b2)))
            score_val = compute_score(y_val, predict_network(X_val, (W1, b1, w2, b2)))
            curve.append((step, score / n, score_val / len(y_val)))
            if score_val > best[0] or not KEEP_BEST_ON_VALIDATION:
                best = (score_val, step, (W1.copy(), b1.copy(), w2.copy(), b2))
            if step % 500 == 0:
                print(name, step, score, "validation:", score_val)

    print(name, "keeps the parameters from step", best[1])
    return best[2], curve


def predict_network(X, model):
    W1, b1, w2, b2 = model
    h = np.tanh(X @ W1 + b1)
    return sigmoid(h @ w2 + b2)


net_oni, curve_net_oni = train_network(X_train, y_train, X_val, y_val, "Network with ONI")
net_without, curve_net_without = train_network(X_train_without, y_train, X_val_without, y_val, "Network without ONI")

pred_net_oni = predict_network(X_val, net_oni)
pred_net_without = predict_network(X_val_without, net_without)

score_net_oni = compute_score(y_val, pred_net_oni)
score_net_without = compute_score(y_val, pred_net_without)

print("\nNeural network:")
print("With ONI:", score_net_oni)
print("Without ONI:", score_net_without)

# Step 8
results = {
    "Reference 1": score_ref1,
    "Reference 2": score_ref2,
    "Logistic with ONI": score_log_oni,
    "Logistic without ONI": score_log_without,
    "Neural network with ONI": score_net_oni,
    "Neural network without ONI": score_net_without
}

table = pd.DataFrame(
    list(results.items()),
    columns=["Model", "Score"]
).sort_values("Score", ascending=False)

print("\nResults:")
print(table.to_string(index=False))

winner = table.iloc[0]["Model"]
print("\nWinner:", winner)


def compute_average_gap(y, p, show=True):  # show=False prints nothing
    groups = np.minimum((p * 10).astype(int), 9)

    gaps = []
    counts = []

    for i in range(10):
        mask = groups == i

        if mask.sum() == 0:
            continue

        predicted = p[mask].mean()
        real = y[mask].mean()
        gap = abs(predicted - real)

        gaps.append(gap)
        counts.append(mask.sum())

        if show:
            print(
                f"{i * 10}-{(i + 1) * 10}%:",
                f"Days={mask.sum()}",
                f"Predicted={predicted:.4f}",
                f"Real={real:.4f}",
                f"Gap={gap:.4f}"
            )

    return np.average(gaps, weights=counts)


def calibration_plot(y, p, title, file_name):
    groups = np.minimum((p * 10).astype(int), 9)

    predicted = []
    real = []

    for i in range(10):
        mask = groups == i

        if mask.sum() > 0:
            predicted.append(p[mask].mean())
            real.append(y[mask].mean())

    # 16:9, with a second panel that counts the days in each group
    fig, (ax1, ax2) = plt.subplots(1, 2)
    ax1.plot([0, 1], [0, 1], "--", color="gray", label="Calibrated")
    ax1.plot(predicted, real, "o-", label="Model")
    ax1.set(xlabel="Predicted probability of rain", ylabel="Share of days it rained", xlim=(0, 1), ylim=(0, 1))
    ax1.set_aspect("equal")
    ax1.grid(alpha=0.3)
    ax1.legend(loc="upper left")
    ax2.bar(np.arange(10) * 10 + 5, np.bincount(groups, minlength=10), width=9, color="tab:gray")
    ax2.set(xlabel="Predicted probability of rain (%)", ylabel="Number of days", xlim=(0, 100))
    fig.suptitle(title)
    save(file_name)


# One report for validation and for the test. The test uses exactly the same code,
# so it has already run (on validation) before the test is opened.
def predict_all(part):
    X = part[columns_with_oni].to_numpy(dtype=float)
    X_without = part[columns_without_oni].to_numpy(dtype=float)
    return {
        "Reference 1": np.full(len(part), rain_average),
        "Reference 2": np.where(part["rained_today"].to_numpy() == 1, p_if_rained, p_if_dry),
        "Logistic with ONI": sigmoid(X @ w_log_oni),
        "Logistic without ONI": sigmoid(X_without @ w_log_without),
        "Neural network with ONI": predict_network(X, net_oni),
        "Neural network without ONI": predict_network(X_without, net_without),
    }


def day_scores(y, p):  # the score of each day (compute_score adds these up)
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return y * np.log10(p) + (1 - y) * np.log10(1 - p)


def month_bootstrap(diff, months, n_boot=2000):
    """Share of resamples in which the first model scores higher. Whole months are
    resampled, with replacement, because rainy and dry days come in streaks."""
    per_month = pd.Series(diff).groupby(months).sum().to_numpy()
    rng = np.random.default_rng(1)
    picks = rng.integers(0, len(per_month), size=(n_boot, len(per_month)))
    return (per_month[picks].sum(axis=1) > 0).mean()


COMPARISONS = [  # the questions in prediction.md
    ("Neural network with ONI", "Logistic with ONI"),
    ("Neural network without ONI", "Logistic without ONI"),
    ("Logistic with ONI", "Logistic without ONI"),
    ("Neural network with ONI", "Neural network without ONI"),
]
LABELS = {"Reference 1": "Ref. 1: always the average", "Reference 2": "Ref. 2: did it rain today?"}


def evaluate(part, title, tag):
    y = part["y"].to_numpy(dtype=float)
    months = (part["target_date"].dt.year * 12 + part["target_date"].dt.month).to_numpy()
    predictions = predict_all(part)
    n = len(y)

    report = pd.DataFrame({"Score": {name: compute_score(y, p) for name, p in predictions.items()}})
    report["Score per day"] = report["Score"] / n
    report["Avg. prob. of what happened"] = 10 ** report["Score per day"]
    report["Average gap"] = [compute_average_gap(y, predictions[name], show=False) for name in report.index]
    report = report.sort_values("Score", ascending=False)

    print(f"\n== {title}: {n} days, it rained on {y.mean():.1%} of them ==")
    print(report.round(4).to_string())
    print("Avg. prob. of what happened = 10^(score per day): the average (geometric mean) probability"
          " that the model gave to what really happened.")

    p_winner = predictions[winner]
    print(f"\nCalibration of the winner ({winner}), by groups of days:")
    print(f"Average gap: {compute_average_gap(y, p_winner):.4f}")
    high = p_winner >= 0.5
    for label, mask in (("50% or more", high), ("less than 50%", ~high)):
        if mask.any():
            print(f"Days it said {label}: it said {p_winner[mask].mean():.1%} on average, and it rained on {y[mask].mean():.1%}")

    print("\nHow sure? Each comparison is repeated on 2000 resamples of whole months, with replacement:")
    for a, b in COMPARISONS + [(winner, "Reference 2")]:
        diff = day_scores(y, predictions[a]) - day_scores(y, predictions[b])
        print(f"{a} vs {b}: score difference {diff.sum():+.2f}; "
              f"{a} scores higher in {month_bootstrap(diff, months):.0%} of resamples")

    probs = report["Avg. prob. of what happened"].iloc[::-1] * 100
    bars = plt.barh([LABELS.get(str(name), str(name)) for name in probs.index], probs.to_numpy(),
                    color=["tab:green" if name == winner else "tab:gray" for name in probs.index])
    plt.bar_label(bars, fmt="%.1f%%")
    plt.xlim(0, 100)
    plt.xlabel("Average probability given to what really happened (%)\n= 10^(score per day); higher is better")
    plt.title(f"Which model predicts best? {title}, {n} days")
    save(f"6_scores_{tag}.png")

    calibration_plot(y, p_winner, f"Is the winner calibrated? {winner}, {title}", f"7_calibration_{tag}.png")


evaluate(val, "Validation 2019-2022", "validation")

# How the models learned: score per day while climbing, for the winner's inputs
with_oni = "with ONI" in winner
fig, (ax_train, ax_val) = plt.subplots(1, 2)
for label, curve in (("Logistic", curve_log_oni if with_oni else curve_log_without),
                     ("Neural network", curve_net_oni if with_oni else curve_net_without)):
    steps, s_train, s_val = np.array(curve).T
    ax_train.plot(steps, s_train, label=label)
    line, = ax_val.plot(steps, s_val, label=label)
    kept = int(np.argmax(s_val)) if KEEP_BEST_ON_VALIDATION else len(steps) - 1
    ax_val.plot(steps[kept], s_val[kept], "o", color=line.get_color())
ax_train.set(title="Training", xlabel="Step", ylabel="Score per day")
ax_val.set(title="Validation (dot = parameters kept)", xlabel="Step")
ax_train.legend()
fig.suptitle(f"Climbing the score, {'with' if with_oni else 'without'} ONI")
save("4_learning_curves.png")

if OPEN_TEST:
    test_df = d.loc[test].copy()

    test_df[continuous] = (
        test_df[continuous] - means
    ) / stds

    evaluate(test_df, "Test 2023-2026", "test")  # the same report as for validation

else:
    print("\nTest locked.")
