# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

| Data | Where it came from | License |
| --- | --- | --- |
| `ciudades/sismos_lima.csv`, `ciudades/sismos_arequipa.csv`, `ciudades/sismos_trujillo.csv`, `ciudades/sismos_tingomaria.csv`: earthquakes of magnitude 4.5 or more within 300 km of each city, 1973-01-01 to 2026-12-17 | USGS ANSS Comprehensive Earthquake Catalog (ComCat), downloaded 2026-12-17 from the FDSN event service https://earthquake.usgs.gov/fdsnws/event/1/ (format=csv, maxradiuskm=300, minmagnitude=4.5, eventtype=earthquake). Citation: U.S. Geological Survey, Earthquake Hazards Program (2017), ANSS Comprehensive Catalog of Earthquake Events and Products, https://doi.org/10.5066/F7MS3QZH | Public domain (U.S. Government data); credit the USGS |
| `peru/sismos_peru.csv`: earthquakes of magnitude 4.5 or more in a rectangle around Peru (18.6°S to 0.2°N, 82.5°W to 68.4°W), 1973-01-01 to 2026-12-17. The plan is to keep only events whose USGS place name contains "Peru". | Same USGS service and citation (minlatitude=-18.6, maxlatitude=0.2, minlongitude=-82.5, maxlongitude=-68.4), downloaded by the student | Public domain (U.S. Government data); credit the USGS |

## Methods and background

These papers are cited, not copied.

| Source | Link | Used for |
| --- | --- | --- |
| Gutenberg & Richter (1944), "Frequency of earthquakes in California", BSSA | https://doi.org/10.1785/BSSA0340040185 | The magnitude law log₁₀ N = a − bM |
| Aki (1965), "Maximum likelihood estimate of b in the formula log N = a − bM and its confidence limits", Bull. Earthquake Res. Inst. Univ. Tokyo 43 | no DOI | The best-score (maximum likelihood) formula for b |
| Utsu (1966), "A statistical significance test of the difference in b-value between two earthquake groups", J. Phys. Earth | https://doi.org/10.4294/jpe1952.14.37 | Correction for magnitudes rounded to 0.1 |
| Gardner & Knopoff (1974), "Is the sequence of earthquakes in Southern California, with aftershocks removed, Poissonian?", BSSA | https://doi.org/10.1785/BSSA0640051363 | Aftershock windows |
| van Stiphout, Zhuang & Marsan (2012), "Seismicity declustering", CORSSA | https://doi.org/10.5078/corssa-52382934 | Formulas for the Gardner-Knopoff windows |
| Woessner & Wiemer (2005), "Assessing the quality of earthquake catalogues: estimating the magnitude of completeness and its uncertainty", BSSA | https://doi.org/10.1785/0120040007 | Mc by maximum curvature + 0.2 |
| Scordilis (2006), "Empirical global relations converting MS and mb to moment magnitude", J. Seismology | https://doi.org/10.1007/s10950-006-9012-4 | Converting mb and Ms to Mw |
| Zechar et al. (2010), "Likelihood-based tests for evaluating space-rate-magnitude earthquake forecasts", BSSA | https://doi.org/10.1785/0120090192 | The N-test |
| Kagan & Jackson (1991), "Seismic gap hypothesis: ten years after", JGR | https://doi.org/10.1029/91JB02210 | Tests of the "seismic gap" idea |
| Rong, Jackson & Kagan (2003), "Seismic gaps and earthquakes", JGR | https://doi.org/10.1029/2002JB002334 | Tests of the "seismic gap" idea |
| Villegas-Lanza et al. (2016), "Active tectonics of Peru: heterogeneous interseismic coupling along the Nazca megathrust, …", JGR Solid Earth | https://doi.org/10.1002/2016JB013080 | GPS: the plates are locked off central Peru |
| Seismological Society of America, historical note on Brady's 1981 prediction for Lima | https://www.seismosoc.org/Publications/srl/SRL_81/srl_81-1_hs.html | Background: a failed prediction for Lima |

Software: Python with numpy, pandas, scipy and matplotlib (open-source licenses).
