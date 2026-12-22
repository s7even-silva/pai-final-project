# My prediction: will it rain tomorrow in Tingo María?

*Translated from Spanish on 2026-12-21. The original, written and committed before the data was downloaded, is `lluvia/prediccion.md` in git commit `10e55fd` (2026-12-20 23:31 -05:00).*

Fill it in **before** you download or look at the data, and don't change it afterward. Commit this file before downloading: that way, the date of the commit serves as proof.

Date I wrote it: __December 20, 2026__

## Predictions

1. **On what percentage of days does it rain in Tingo María?** ("rainy day" by the rule you choose below)
   My number: __20__ %. I am __80__ % sure that the true value is between __10__ % and __40__ %.

2. **Does today's rain help predict tomorrow's?**
   If it rained today, the probability that it rains tomorrow is __40__ %. If it didn't rain today, it is __10__ %.
   I am __60__ % sure that I won't be off by more than 10 points on either of the two.

3. **Does the neural network beat the logistic regression on the locked test set?** (the higher score wins)
   Yes. I am __70__ % sure.

4. **Will the best model come out calibrated, overconfident or underconfident on the test set?** (calibrated: when it says 70%, it rains on about 70% of those days)
   My answer: __overconfident__. I am __50__ % sure.

## Decisions (mark one option with [x])

**Place and data (fixed):** Tingo María (lat −9.295, lon −75.998), daily rain from Open-Meteo. This is reanalysis data (ERA5): a weather model corrected with observations, not a rain gauge in the city.

**What is a "rainy day"?**
- [X] 1 mm or more in the day, the usual rule in climatology. *Recommended.*
- [ ] 0.1 mm or more, any drizzle.

**Which years do I use?**
- [X] 1980–2026: since there have been satellites, the data is more reliable. *Recommended.*
- [ ] 1940–2026: more data, but the old data is less reliable.

**Locked test set** (opened only once, at the end):
- [X] 2023-01-01 to 2026-12-19, about 4 years. *Recommended: more days to measure calibration.*
- [ ] 2025-01-01 to 2026-12-19, about 2 years.

Validation uses the 4 years before the test set, and training uses everything before that.

**What does the model know about today to predict tomorrow?**
- [X] Whether it rained, how much it rained, the humidity, the pressure, the maximum and minimum temperature, and the month. *Recommended: the network needs several inputs to have something to learn.*
- [ ] Only whether it rained, and the month.

**Do I include El Niño?** It would be one more input: NOAA's ONI index, one number per month that measures how warm (El Niño) or cold (La Niña) the water of the central Pacific is.
- [X] Yes, and I compare the validation score with and without El Niño. *Recommended: it costs little and it is a clean comparison.*
- [ ] No.

If I include it, my prediction: does knowing whether there is an El Niño improve the validation score? Yes. I am __90__ % sure.

**Models (fixed):**
- Logistic regression: P(rain tomorrow) = σ(weighted sum of today's inputs).
- Small neural network: one hidden layer of 8 neurons, with the same inputs.
- Two simple baselines: "always the average share of rainy days" and "only look at whether it rained today".

I pick the best one by its validation score (log₁₀ of the likelihood; higher is better). On the test set, I measure all of them only once, with the score and the average gap.
