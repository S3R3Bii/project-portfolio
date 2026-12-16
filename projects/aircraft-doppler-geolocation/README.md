<a id="aircraft-sound-as-a-geolocation-signal"></a>

# Can one flyover identify an aircraft and locate the recorder?

Use the sound to shortlist flight paths for review. In a reconstruction of one flyover, the aircraft the participant named ranked **first of 358** on pitch-curve fit under both models, but second and fifth on a spectral check. The analyst already knew the aircraft and approximate recording location before the corrected search, so an identification or a location claim needs a new blind test.

<a id="capture-time-inference-and-retrospective-validation"></a>
<a id="abstract"></a>

## Results

The search fitted a listener position for each ranked aircraft. The table follows the same aircraft, anonymized as A-27, even when another aircraft scored higher.

| Pitch model | Scoring rule | A-27 rank | Distance to reference |
|---|---|---:|---:|
| Constant | Curve error | 1 / 358 | 56.5 m |
| Up to 3% drift | Curve error | 1 / 358 | 79.1 m |
| Constant | Spectral contrast | 2 / 358 | 167.6 m |
| Up to 3% drift | Spectral contrast | 5 / 358 | 158.6 m |

[Distances](data/corrected_location_validation.csv) measure how far A-27’s fitted listener positions fell from the participant’s approximate recording point. Its accuracy is unknown. The smaller distances cannot establish a reliable search radius.

<a id="study-design"></a>
<a id="research-questions"></a>

## Which timestamp belongs to the sound?

The [search history](figures/chronology.pdf) starts with a date-only search that declined to identify a unique aircraft. The next run used upload time as the recording time. Its estimated location missed the reference by **55 km**. The [notebook](notebooks/Aircraft_Audio_Geolocation.ipynb) separates those 42 candidates from the corrected search.

Upload time describes a file transfer. Capture time determines which flight paths could have produced the sound. The corrected search used capture metadata and measured sound, with a two-second allowance in either direction for the unsynchronized device clock. Neither the supplied identity nor the location entered the fitting code. Because disclosure preceded the rerun, comparing the distances across searches cannot establish an accuracy improvement.

## Why the top candidate ranks first

Two clips captured the same pass. The analysis kept the **15.160-second gap** empty. The missing interval supplies no evidence of silence. Across 62 measured time blocks, spacing between related tones changed as the aircraft approached and receded.

The model predicted that change for each flight path, allowing the listener position, clock offset and emitted pitch to vary. The closest match had the smallest root mean square (RMS) error, a measure of typical curve mismatch in hertz that gives larger misses more weight.

[![Five lowest curve errors and three leading fits. A-27 narrowly leads under both pitch assumptions. Blank intervals mark missing audio.](figures/candidate_selection.png)](figures/candidate_selection.png)

A-27 led the runner-up by 0.0131 Hz with constant pitch and 0.0205 Hz with drift. Neither gap establishes the chance of a false match. The spectral check rewarded stronger sound along predicted frequency bands. It reused the recording and considered only positions retained by the curve search.

## Limitations and next experiment

Even with A-27 fixed, a [second fit](data/conditional_spatial_profile_radial.csv) about 2.5 km from the best position in a separate grid search increased the drifting model’s error by just 0.027 Hz. A tight search around one point could miss another plausible position.

A prospective test should verify the recording clock independently, predefine the scoring and abstention rules, then withhold aircraft identities and surveyed recorder positions until predictions are locked. Across separate flyovers, measure false matches, declined cases and location errors separately.

<details>
<summary>Search coverage, competing scores and recording conditions</summary>

## Method

The [search log](data/corrected_search_summary.json) records 6,743 aircraft in the broad scan. Of those, 3,880 had enough trajectory coverage for an initial fit. The top 200 from each pairing of two pitch models and two scores yielded 361 distinct candidates for refinement.

[![Search stages from the capture window to four overlapping candidate lists and the final model rankings. Grid sketches show search spacing.](figures/flow_counts.png)](figures/flow_counts.png)

The [candidate table](data/corrected_candidate_scores.csv) includes 357 aircraft with fits under both models, one with constant pitch alone, one with drift alone and two with neither. That leaves 359 with any fit and 358 per model. Lower curve error and higher spectral contrast are better. A star marks A-27. Type labels come from archive records.

[![Curve mismatch in hertz and spectral contrast in decibels for each ranked aircraft. The star has the smallest curve error but other aircraft have higher contrast.](figures/score_scatter.png)](figures/score_scatter.png)

[![A-27’s fitted recording positions fall 56.5 and 79.1 meters from the reference using curve error and 167.6 and 158.6 meters away using spectral contrast.](figures/corrected_location_agreement.png)](figures/corrected_location_agreement.png)

## Observer geometry and recording conditions

The sound travels from the aircraft’s earlier position to the listener. That distance combines horizontal separation with height above the microphone. Terrain, wind and source pitch can all change a fit. Low-frequency sound can reach indoors, but no indoor localization test was performed. The report covers propagation on pages 2–3 and alternative positions on page 10.

</details>

## Repository guide

- [Technical report](Audio_Location_Public.pdf) by James N. Jean IV · [LaTeX source and figures](manuscript/) · [Original project ZIP](Aircraft_Audio_Public_Project.zip), including the earlier edition.
- [Anonymized measurements and scores](data/) · [Propagation code](src/) · [Consistency tests](tests/) · [Public release boundaries](publication_scope.json).

## Sources

The analysis uses the [ADSB.lol archive](https://github.com/adsblol/globe_history_2026), [NOAA ETOPO 2022](https://www.ncei.noaa.gov/products/etopo-global-relief-model) and [NCEP GFS atmospheric fields](https://www.nco.ncep.noaa.gov/pmb/products/gfs/). The [original demonstration](https://youtu.be/UytYrhYLOKI) inspired the approach.

## Run the single notebook

View the [executed notebook](notebooks/Aircraft_Audio_Geolocation.ipynb) directly, or download it and run these commands from its directory in a Python environment.

```bash
python -m pip install numpy pandas matplotlib jupyterlab ipykernel
jupyter lab Aircraft_Audio_Geolocation.ipynb
```

Choose **Restart Kernel and Run All Cells**. After installation, the notebook uses embedded tables to redraw the retained results and run synthetic checks of the equations offline. The public files omit the audio, original spectral pixels, recording dates and times, flight identifiers, geographic tracks and coordinates. They cannot repeat the original signal extraction or the full trajectory and weather search.
