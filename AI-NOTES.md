# AI notes

Tool: Claude Code (model Claude Opus 5.5, by Anthropic), in VS Code. These notes are for declaring the use of AI when submitting (see `AI-POLICY.md`).

## How the idea came about

- The student started with a project about earthquakes in Lima. On 20-Dec-2026 they dropped it because they wanted two things: for the probability to come from a logistic regression or a small neural network (among the last topics of the course), and a simpler project. That work stayed in the git history (commit `f9901d9`).
- They asked for ideas with the essence of the ones on the course website: simple, without many nuances and quick to code, not necessarily on the same kind of topic. The AI proposed three options: rain in Tingo María, calibration of chess ratings, or continuing with the earthquakes. Tingo María came from the fact that, at the start, the student had asked for ideas tied to the jungle and to Tingo María.
- The student chose "Will it rain tomorrow in Tingo María?".

## What the student did or decided

- Decided to switch projects so that the model would be a logistic regression or a neural network.
- Chose the question from among the AI's options.
- Asked whether the model would take into account the factors that rain depends on: the day's conditions, the month, and climate factors like El Niño. That is where the option to include El Niño came from.
- Wrote their predictions in `rain/prediction.md` (originally in Spanish, `lluvia/prediccion.md`) and chose the options: rainy day = 1 mm or more, years 1980–2026, locked test set from 2023-01-01 to 2026-12-19, all of the day's inputs, and including El Niño. Saved it in git (commit `10e55fd`, 20-Dec-2026 23:31) before downloading the data.
- Downloaded the Open-Meteo data (`rain/tingo_maria.csv`) with the command the AI gave them.
- Decided to write the analysis code themselves, and wrote it, in Spanish: `lluvia/analisis.py` (now `rain/analysis.py`), following `rain/GUIDE.md`. Ran it with the test set locked (`OPEN_TEST = False`).
- Asked the AI to add to their code the extra outputs and figures it needed, and to translate the whole project into English, code included, because the course is in English. Asked to commit their Spanish code first (commit `d43c112`) and the translation after.
- Decided to keep the parameters with the best validation score, before opening the test set.
- Decided to switch the data to ERA5 only, before opening the test set.
- Asked to remove the `[AI]` marks from the code, because the git history already shows which parts they wrote: their Spanish code is commit `d43c112`.
- Opened the locked test set once, on 21-Dec-2026, by running the code with `OPEN_TEST = True`. The output is `rain/results.txt` (commit `4df1288`).
- Decided what the calibration result means: the winner is slightly underconfident on rainy days (when it says rain is likely, it rains about 5 points more often), and part of the gap comes from the test years being rainier than validation.
- Chose a PDF writeup instead of an app.
- Recorded their screen while opening the locked test set and put the recording in `video/scenes/`. Asked the AI to rename it and keep it out of git.
- Asked the AI to make the video script a bit more compact and meaningful, rather than very exact, so that it isn't too long with a closing line about the rain (it was raining while they worked on the project).
- Asked the AI to make the commits for this part of the work itself, with no description.
- Asked the AI to improve the look of the video's pictures with design skills: minimalist and elegant, but still showing all the needed information, with the palette chosen by the AI.
- Still to do: record the voice for the video (then Claude builds the video), and submit.

## What the AI did

- Proposed the three options and checked that the Open-Meteo and Lichess data can be downloaded, without showing the student any rain data from Tingo María.
- At the student's request, deleted the earthquake files and the starter pack zip from the repository, and returned `SOURCES.md` to the course template.
- Wrote the `rain/prediction.md` template. The questions and the options are the AI's; the answers and the choices are the student's.
- Added the option to include El Niño (NOAA's ONI index) to the template, and checked that this file can be downloaded.
- Downloaded the ONI index (`rain/oni.txt`). Checked both files (rows, dates, missing days, empty values) without looking at the rain values, and recorded the sources in `SOURCES.md` with the verified licenses.
- Wrote `rain/GUIDE.md`, a step-by-step guide with the formulas and pandas and numpy hints, so that the student could write the code. Using the installed library versions, it checked that the hints work and how many rows each part should have, without looking at the rain values.
- Reviewed `rain/analysis.py` when the student asked (21-Dec-2026): found no errors and no leaks of information from the test set, and suggested what to add before opening the test set.
- Translated the project into English and renamed the files (`lluvia/` became `rain/`). A helper AI agent translated the documents, and Claude checked them. The translated code gives exactly the same numbers as the student's Spanish code.
- At the student's request, added to `rain/analysis.py` the following. These lines were first marked `[AI]`; the marks were removed at the student's request, and the git diff after commit `d43c112` shows them.
  - The validation score is checked every 100 steps, and each model keeps the parameters with the best validation score. This applies the rule in `rain/GUIDE.md`: if validation goes down while training goes up, use fewer steps. It can be turned off with `KEEP_BEST_ON_VALIDATION = False`.
  - One report runs the same code on validation and on the test set: score per day, average gap for each model, the winner's calibration, and comparisons repeated on 2000 resamples of whole months.
  - Empty last days in the data are skipped.
  - 7 figures at 1920×1080, for the video and the writeup.
  - Claude ran it with the test set still locked.
- Found, before the test set was opened, that Open-Meteo's default model ("best match") mixes ERA5 (up to 2016) with ECMWF IFS (from 2017). In the downloaded file, days with rain drop from about 67% to 41–53% in exactly 2017, while ERA5 alone stays at 63–68%. The download command the AI gave did not ask for ERA5 only, although `rain/prediction.md` says the data is ERA5. That was the AI's mistake. After the student decided to switch, the AI downloaded the same query with ERA5 only (`models=era5`) on 21-Dec-2026, replaced `rain/tingo_maria.csv`, made the figures again and updated `SOURCES.md`. ERA5 arrives about 5 days late, so the data ends on 2026-12-15 and the locked test set has 1,445 days instead of 1,449.
- Fixed three type warnings that VS Code showed in the AI's code. They didn't change any result.
- Found that the neural network starts to memorize: its validation score peaks at about 2000–3000 steps and then goes down while the training score keeps going up.
- Drafted the video script (`video/script.md`) from the test results, for the student to edit and record.
- Drafted the 2-page writeup (`writeup/writeup.tex`, compiled to `writeup/writeup.pdf`) with the real results. A helper AI agent wrote the first draft, and Claude checked every number against `rain/results.txt`. The student gave their name and chose the calibration reading, and Claude put both in.
- A helper AI agent made the thumbnail (`thumbnail/thumbnail.png`), the title, model and data slides (`video/scenes/*.png`, made by `video/make_cards.py`), and `video/make_video.py`, which puts the slides and figures together with the student's voice and changes scene at the pauses. Claude checked the pictures, and checked the thumbnail's calibration curve against `rain/results.txt`.
- At the student's request, shortened the video script from about 132 to about 108 spoken words: fewer exact numbers, more of what each result means, and a closing line about the rain. It split the test scene in two, so that the student's screen recording, sped up, plays while they say they opened the test set. Renamed the recording to `video/scenes/05_test_run.mp4` and added it to `.gitignore`. Tested `video/make_video.py` with a made-up test sound (not a voice), outside the project.
- Added the video script, the thumbnail and the video editing to the AI-use line of the writeup. To keep the writeup at 2 pages, it removed the paper's title from the ERA5 citation.
- Made the commits for this part of the work, at the student's request.
- At the student's request, gave all the figures, the slides and the thumbnail one look, using the dataviz and Impeccable design skills:
  - a light warm background, the Lato font, and dark text;
  - blue for the data and the models, amber for the student's guesses, and gray for everything else;
  - the blue and amber pair passed the dataviz skill's color-blindness check;
  - every title now says what its figure shows, and the guesses figure is now a dot chart.
- Only the drawing code changed. Claude ran `rain/analysis.py` again to redraw the figures, and the models and numbers did not change: the output is identical to `rain/results.txt` (checked with diff). The writeup uses the new figures.
