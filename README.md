# Ecg-Arrhythmia-Classification
Patient-wise ECG arrhythmia classification on the MIT-BIH database using a 1D CNN, with clinical evaluation metrics and a Streamlit demo. Research prototype, not for clinical use.

# ECG Arrhythmia Classification

Irregular heartbeats can be missed during long ECG recordings. This project classifies individual heartbeats from the MIT-BIH Arrhythmia Database into AAMI classes (N, S, V, F, Q), so that abnormal beats can be flagged for clinician review.

**Planned approach**
- Patient-wise train/test split to avoid data leakage
- Random forest baseline and a 1D CNN in PyTorch
- Per-class sensitivity, specificity, precision, F1 and AUC
- Error analysis and a Streamlit demo

**Status:** in progress

**Disclaimer:** This is a decision-support research prototype. It is not a diagnostic tool and is not for clinical use.
