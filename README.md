# ECG Arrhythmia Classification

Patient-wise heartbeat classification on the MIT-BIH Arrhythmia Database, with clinical evaluation metrics, per-patient analysis, uncertainty estimates, error analysis and a demo.

**Live demo:** https://ecg-arrhythmia-classification-bjge6utzmoufzirbq6wudy.streamlit.app/

> **Not for clinical use.** This is a research prototype, not a diagnostic tool.

## Clinical problem
Irregular heartbeats can be missed during long ECG recordings. The aim is to flag abnormal beats for clinician review.

## Key findings
- On unseen patients, ventricular (V) beats were detected well (sensitivity 0.83, 95% CI 0.63 to 0.92).
- Supraventricular (S) and fusion (F) beats were almost completely missed.
- Accuracy above 92% hid these failures.
- Results depend heavily on a few patients: record 232 holds 75% of test S beats, and record 213 holds 93% of test F beats.
- Threshold tuning raised abnormal-beat sensitivity only from 49.8% to at most 56.8%, so the limit is in the model's scores, not the decision threshold.
- A random forest matched the CNN on the test set (macro F1 0.473 vs 0.466, within the CNN's confidence interval).

## Dataset
[MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/1.0.0/) (PhysioNet): 360 Hz, lead MLII used here.

We used 43 of the 48 records (98,669 beats). Four paced records were excluded, as was record 201, which shares a patient with record 202. The Q class was excluded (15 beats).

| Split | Records | Beats | N | S | V | F |
|---|---|---|---|---|---|---|
| Train | 18 | 42,271 | 38,442 | 540 | 2,891 | 398 |
| Validation | 3 | 6,737 | 5,749 | 275 | 699 | 14 |
| Test | 22 | 49,661 | 44,218 | 1,836 | 3,219 | 388 |

No patient appears in more than one split. This follows the published DS1/DS2 split, with validation records taken from DS1.

## Method
1. Band-pass filter (0.5 to 40 Hz).
2. Cut a window around each annotated R-peak (0.25 s before, 0.45 s after) and normalise it.
3. Add three timing features: previous RR, next RR and a prematurity ratio.
4. Baseline: random forest on beat samples and timing features.
5. Deep model: 1D CNN with three convolution blocks, using the timing features in the final layers.
6. Final CNN: average of three models with different random seeds (unweighted loss, learning rate 3e-4).

## Model selection (validation macro F1)
| Experiment | Macro F1 |
|---|---|
| Random forest | 0.323 |
| CNN, class weights, learning rate 1e-3 | 0.400 |
| CNN, class weights, 3e-4 (mean of 3 runs) | 0.374 |
| CNN, no class weights, 3e-4 (mean of 3 runs) | 0.430 |
| Ensemble of the 3 unweighted CNNs (selected) | 0.431 |

## Test results
| Metric | Random forest | CNN ensemble |
|---|---|---|
| Macro F1 | 0.473 | 0.466 |
| Accuracy | 0.923 | 0.938 |

| Class | RF sens. | RF spec. | RF precision | RF AUC | CNN sens. | CNN spec. | CNN precision | CNN AUC |
|---|---|---|---|---|---|---|---|---|
| N | 0.972 | 0.546 | 0.946 | 0.897 | 0.993 | 0.498 | 0.941 | 0.801 |
| S | 0.009 | 1.000 | 0.889 | 0.708 | 0.004 | 1.000 | 0.615 | 0.533 |
| V | 0.883 | 0.997 | 0.950 | 0.995 | 0.826 | 0.998 | 0.962 | 0.988 |
| F | 0.005 | 0.976 | 0.002 | 0.663 | 0.000 | 0.995 | 0.000 | 0.493 |

The CNN flagged only about half of all abnormal test beats (2,712 of 5,443).

![CNN confusion matrix](cnn_confusion.png)
![Random forest confusion matrix](rf_confusion.png)

## Per-patient results
Test performance varied widely between patients (full table: `per_patient_results.csv`).

| Record | Accuracy | What stands out |
|---|---|---|
| 232 | 0.223 | 1,381 S beats (75% of all test S beats); only 4 flagged as abnormal |
| 213 | 0.858 | 362 F beats (93% of all test F beats); none detected |
| 228 | 0.903 | V sensitivity only 0.464 (362 V beats) |
| 105 | 0.971 | V sensitivity 0.049 (41 V beats) |
| 200 | 0.970 | V sensitivity 0.944 (825 V beats) |
| 221 | 0.999 | V sensitivity 0.997 (396 V beats) |

Excluding record 232, S sensitivity was still only about 2%. Among the nine patients with at least 40 V beats, V sensitivity ranged from 5% to 99.7%. Pooled metrics are therefore dominated by a few patients, and F-class performance rests essentially on one patient.

## Operating-point analysis
Using the abnormal-vs-normal score (1 − P(normal)), test AUC was 0.80 and average precision 0.65. Thresholds were chosen on validation normals only and then applied to the test set.

| Setting | Specificity | Abnormal sens. | S flagged | V flagged | F flagged |
|---|---|---|---|---|---|
| Default (argmax) | 0.993 | 0.498 | 0.014 | 0.830 | 0.036 |
| Validation-tuned, target specificity 0.90 | 0.964 | 0.568 | 0.055 | 0.919 | 0.082 |
| Validation-tuned, target specificity 0.95 | 0.979 | 0.552 | 0.038 | 0.905 | 0.054 |
| Validation-tuned, target specificity 0.98 | 0.991 | 0.519 | 0.019 | 0.861 | 0.039 |

"Flagged" means labelled as any abnormal class, so these S and F values differ from the class-specific sensitivities in the test results table.

![Operating points](operating_points.png)

Threshold tuning raised abnormal sensitivity to at most 56.8% (specificity 96.4%), mainly by improving V detection (83% to 92%), while S and F stayed below 6% and 9%. The targeted specificities did not transfer from validation to test (0.90, 0.95 and 0.98 became 0.96, 0.98 and 0.99), reflecting the small validation set. Threshold tuning therefore does not fix S and F detection, which would need better features or more diverse training data.

## Uncertainty
95% bootstrap confidence intervals (1,000 resamples of the 22 test patients):

| Metric | Estimate | 95% CI |
|---|---|---|
| Macro F1 | 0.466 | 0.430 to 0.488 |
| Accuracy | 0.938 | 0.874 to 0.980 |
| V sensitivity | 0.826 | 0.627 to 0.917 |
| S sensitivity | 0.004 | 0.000 to 0.026 |
| F sensitivity | 0.000 | 0.000 to 0.000 |

F sensitivity was 0 in every resample, but only about seven test patients have F beats and one patient holds 93% of them, so the F estimate is not reliable. Intervals do not account for model-selection uncertainty from the small validation set.

## What I tried
- Random forest vs CNN, with and without class weights, and two learning rates.
- Averaging three CNNs with different random seeds.
- Threshold tuning on validation to trade specificity for sensitivity.
- Result: V detection improved, but S and F stayed essentially undetected.

## Error analysis
- S beats were almost all classified as normal. In record 232 they are premature but shaped much like the patient's other beats.
- Some premature, wide, upright V beats (record 228) were missed, suggesting limited generalisation across V shapes.
- F beats were not detected. Training examples came mainly from a single patient.

![Error examples](error_examples.png)

## Limitations
- Small, old, single-centre dataset (recorded 1975 to 1979).
- Only three validation patients, so model selection was unreliable.
- Results are dominated by a few patients (see per-patient results).
- Relies on cardiologist-annotated R-peaks; no beat detector is included.
- Uses the next RR interval, so it is not suited to instant real-time use.
- One lead only, and no external validation.
- Demo scores are not calibrated probabilities.

## Ethical notes
Missed abnormal beats could give false reassurance, so a "Normal" output must never be used to rule out disease. Performance across age, sex and ethnicity was not assessed. Any clinical use would need external validation and regulatory approval.

## Run the demo locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `01_explore.ipynb`: data preparation, training and evaluation, plus the extended analysis (per-patient results, operating points, bootstrap intervals)
- `app.py`, `ecgnet_ensemble.pt`, `samples.npz`: demo
- `per_patient_results.csv`, `operating_points.csv`, `bootstrap_ci.csv`, `operating_points.png`: extended analysis outputs
- other `*.csv`, `*.png`, `cnn_test_probs.npy`: test results and figures

## Future work
- Better S detection with richer timing and P-wave features.
- Patient-balanced training, since F examples come mainly from one patient.
- Testing on a second database for external validation.
- Explainability.

## References
- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng Med Biol Mag. 2001;20(3):45-50.
- Goldberger AL, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101(23):e215-e220.

*Built with AI assistance for code and drafting.*
