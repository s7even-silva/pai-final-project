# Video script (about 108 words, under 60 seconds)

Read it at a calm, normal pace. Leave a pause of about 1 second between scenes, a little longer than your pauses between sentences: the pauses tell the editing script where each scene starts.

| Scene | On screen | Words |
| --- | --- | --- |
| 1 | Title: "Will it rain tomorrow in Tingo María?" | Will it rain tomorrow in Tingo María, my hometown in the Peruvian jungle? |
| 2 | `rain/figures/1_guess_vs_data.png` | Before seeing any data, I guessed one rainy day in five. It's two in three. |
| 3 | Diagram of the two models | A logistic regression and a small neural network turn today's weather, the month and El Niño into tomorrow's chance of rain. |
| 4 | `rain/figures/4_learning_curves.png` | Both learn their parameters by climbing the score; I kept each at its validation peak. |
| 5 | My screen recording of the run that opened the test, sped up | Then I opened my locked test set, just once. |
| 6 | `rain/figures/6_scores_test.png` | Both models beat a rain-follows-rain rule, and the network won by a hair. |
| 7 | `rain/figures/7_calibration_test.png`, then "Data: Open-Meteo (ERA5), NOAA ONI" | It's nearly calibrated, a bit underconfident on rainy days. El Niño barely helped. And it rained while I made this. |

The numbers behind "won by a hair" (test 2023–2026, `rain/results.txt`): on average the networks gave 66.6–66.7% to what really happened, the logistic regressions 66.4–66.5%, and the rain-follows-rain rule (Ref. 2) 61.3%. "On average" means 10^(score per day).
