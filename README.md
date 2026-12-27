# ECG Arrhythmia Classification

Patient-wise heartbeat classification on the MIT-BIH Arrhythmia Database, with clinical evaluation metrics, error analysis and a demo.

**Live demo:** https://ecg-arrhythmia-classification-bjge6utzmoufzirbq6wudy.streamlit.app/

> **Not for clinical use.** This is a research prototype, not a diagnostic tool.

## Clinical problem
Irregular heartbeats can be missed during long ECG recordings. The aim is to flag abnormal beats for clinician review.

## Key findings
- On unseen patients, ventricular (V) beats were detected well.
- Supraventricular (S) and fusion (F) beats were almost completely missed.
- A random forest matched or beat the CNN on the test set.
- Accuracy above 92% hid these failures.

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

## Error analysis
- S beats were almost all classified as normal. In record 232 they are premature but shaped much like the patient's other beats.
- Some premature, wide, upright V beats (record 228) were missed, suggesting limited generalisation across V shapes.
- F beats were not detected. Training examples came mainly from a single patient.

![Error examples](error_examples.png)

## Limitations
- Small, old, single-centre dataset (recorded 1975 to 1979).
- Only three validation patients, so model selection was unreliable.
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
- `01_explore.ipynb`: data preparation, training and evaluation
- `app.py`, `ecgnet_ensemble.pt`, `samples.npz`: demo
- `*.csv`, `*.png`, `cnn_test_probs.npy`: results

## Future work
Better S detection with richer timing and P-wave features, testing on a second database, and explainability.

## References
- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng Med Biol Mag. 2001;20(3):45-50.
- Goldberger AL, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101(23):e215-e220.

*Built with AI assistance for code and drafting.*
