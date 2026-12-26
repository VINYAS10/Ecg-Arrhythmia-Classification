# Ecg-Arrhythmia-Classification
Patient-wise ECG arrhythmia classification on the MIT-BIH database using a 1D CNN, with clinical evaluation metrics and a Streamlit demo. Research prototype, not for clinical use.

# ECG Arrhythmia Classification

Irregular heartbeats can be missed during long ECG recordings. This project classifies individual heartbeats from the MIT-BIH Arrhythmia Database into AAMI classes (N, S, V, F, Q), so that abnormal beats can be flagged for clinician review.

**Planned approach**
- Patient-wise train/test split to avoid data leakage
- Random forest baseline and a 1D CNN in PyTorch
- Per-class sensitivity, specificity, precision, F1 and AUC
- Error analysis and a Streamlit demo

## Dataset
43 recordings with 98,669 labelled beats, about 21.5 hours of ECG.
[MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/1.0.0/) (PhysioNet).

- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng Med Biol Mag. 2001;20(3):45-50.
- Goldberger AL, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101(23):e215-e220.
  
**Status:** in progress

**Disclaimer:** This is a decision-support research prototype. It is not a diagnostic tool and is not for clinical use.
