# Guide to writing the code

*Translated from the Spanish guide the AI wrote on 2026-12-20.*

You write the code yourself. Here are the steps, the formulas and some pandas and numpy hints.

- **Where:** in a single file, `rain/analysis.py`. The figures go in `rain/figures/`.
- **How to run it:** from the project folder, with `python3 rain/analysis.py`. Run it after each step and check what it prints.
- **Libraries:** numpy, pandas and matplotlib, which are already installed. You write the models with numpy; that way you see how they learn.
- **Test-set rule:** at the top of the file, put `OPEN_TEST = False`. While it is `False`, nothing is computed on the test set. You change it to `True` only once, at the end, and after that you don't touch the model anymore.
- **Watch out:** `d.tail()` and any plot of the whole series show days from the test set. To look at the data, use `d.head()`.

## Step 1. Read the data

- Use `pd.read_csv("rain/tingo_maria.csv", skiprows=3, parse_dates=["time"])`. The first 3 lines describe the location; they are not data.
- Give the columns short names, for example `d.columns = ["date", "rain", "humidity", "pressure", "tmax", "tmin"]`.
- **Check:** you should get 17 155 rows and 6 columns.

## Step 2. What you want to predict: will it rain tomorrow?

- `y` is 1 if it rains 1 mm or more tomorrow, and 0 if not.
- `d.rain.shift(-1)` puts in each row the rain of the next row, that is, tomorrow's rain.
- The last row has no tomorrow, so delete it.

## Step 3. What the model knows about today (the inputs)

- `rained_today`: 1 if it rained 1 mm or more today, 0 if not.
- `rain_today`: `np.log1p(rain)`. The logarithm shrinks the days with huge rains so that they don't dominate.
- `humidity`, `pressure`, `tmax` and `tmin`: as they are.
- The month: 12 columns of zeros and ones, with `pd.get_dummies(d.date.dt.month, prefix="month", dtype=float)`. Since each month has its own weight, you don't need a separate b term.
- El Niño (`oni`):
  - Read `rain/oni.txt` with `pd.read_csv("rain/oni.txt", sep=r"\s+")`. The `ANOM` column is the ONI index.
  - Each row is a 3-month season. DJF is centered on January (month 1), JFM on February (2), and so on up to NDJ, centered on December (12). `YR` is the year of the middle month.
  - **Each day gets the season centered 2 months earlier:** a day in March gets the one centered on January. It is the latest one already published on that day, so the model doesn't use information from the future.
  - Hint: turn the year and the month into a single number, year·12 + month. That way, "2 months earlier" means subtracting 2. Build that number in both tables and join them with `merge`.
- **Check:** no input should have missing values (`.isna().sum()`).

## Step 4. Split by dates

Split by the date of the day you are predicting, that is, tomorrow's date: `d.date + pd.Timedelta(days=1)`.

- Training: tomorrow falls between 1980-01-02 and 2018-12-31.
- Validation: tomorrow falls between 2019-01-01 and 2022-12-31.
- Locked test set: tomorrow falls between 2023-01-01 and 2026-12-19.
- **Check:** you should get 14 244, 1 461 and 1 449 rows.

Then standardize `rain_today`, `humidity`, `pressure`, `tmax`, `tmin` and `oni`: from each one, subtract its mean and divide by its standard deviation, **both computed only on the training set**. The columns of zeros and ones stay as they are. Without this, climbing the score step by step (gradient ascent) moves very slowly.

## Step 5. The score and the two baselines

- The score is the one from the course: `score = Σ [ y·log10(p) + (1 − y)·log10(1 − p) ]`. Higher is better. If you get −inf, clip p with `np.clip(p, 1e-9, 1 - 1e-9)`.
- Baseline 1, "always the average": p is the fraction of rainy days in the training set, the same for every day.
- Baseline 2, "only look at whether it rained today": it uses two numbers taken from the training set.
  - Among the days when it rained today, the fraction when it rains tomorrow.
  - The same, among the days when it didn't rain today.
- Compute the validation score of both baselines.
- **Your predictions 1 and 2 are exactly these numbers.** Print them and compare them with what you wrote.

## Step 6. Logistic regression

- Model: p = σ(X·w), with σ(z) = 1 / (1 + e^(−z)).
- Start with w = 0 and repeat this about 3000 times, with lr = 0.5:
  - p = σ(X·w)
  - w ← w + lr · Xᵀ(y − p) / n, where n is the number of training days.
- Xᵀ(y − p) / n points in the direction in which the score goes up. It is the same "climbing in small steps" that you saw with b for the earthquakes.
- **Check:** print the training score every 500 steps. It should go up and then level off.
- Train two versions, one with `oni` and one without `oni`, and compare their validation scores. That is your El Niño question.
- Print each weight next to the name of its input, from largest to smallest, ignoring the sign. That way you see which factor weighs the most. A bar chart of the weights looks good in the video.

## Step 7. Small neural network (8 neurons)

- Model: h = tanh(X·W₁ + b₁), with 8 neurons, and then p = σ(h·w₂ + b₂).
- Start with W₁ and w₂ random and small: `rng = np.random.default_rng(0)` and `rng.normal(0, 0.5, size)`. b₁ and b₂ start at 0.
- Repeat this about 5000 times, with lr = 0.5:
  - Forward: compute h and p.
  - d = y − p
  - Slopes for the output: hᵀ·d / n for w₂, and the mean of d for b₂.
  - Carry the error back to the hidden layer: dh = (d as a column times w₂ as a row, with `np.outer`) × (1 − h²). The derivative of tanh is 1 − tanh².
  - Slopes for the hidden layer: Xᵀ·dh / n for W₁, and the column means of dh for b₁.
  - Add lr × each slope to its parameter.
- **Check:** the training score should go up. Also look at the validation score every 500 steps. If the validation score goes down while the training score keeps going up, the network is memorizing: use fewer steps.
- As with the logistic regression, train one version with `oni` and one without `oni`.

## Step 8. Pick the winner and open the test set (only once)

- Print a table with the validation score of the 6 models (2 baselines, 2 logistic regressions and 2 networks). The highest one wins.
- Only if `OPEN_TEST = True`, compute the test score of the 6 models and the average gap of the winner.
- **Average gap:** use the exact definition from the lesson. The usual one is this:
  - Group the test days by the probability the model gave: 0–10%, 10–20%, …, 90–100%.
  - In each group, the gap is |average probability the model gave − fraction of days on which it rained|.
  - The average gap is the average of the gaps, weighted by how many days each group has.
- **Calibrated, overconfident or underconfident?**
  - If in the high groups it rains less than the model said, and in the low groups it rains more, the model went too far toward the extremes: it is overconfident.
  - If it is the other way around, it fell short: it is underconfident.
  - If the gaps are small, it is calibrated.
- Figure: for each group, the probability the model gave against the real fraction, with the diagonal as a reference. Save it in `rain/figures/`.

## While you code

- Commit each time a step works.
- If something fails or you want me to check a step, tell me "check step N".
