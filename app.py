import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
import torch
import torch.nn as nn

NAMES = {"N": "Normal", "S": "Supraventricular", "V": "Ventricular", "F": "Fusion"}
CLASSES = list(NAMES)
MEANING = {
    "N": "Not an early ventricular or supraventricular beat. Includes bundle branch block, so it does not mean a healthy heart.",
    "S": "An unusual beat that starts in the upper chambers of the heart.",
    "V": "An unusual beat that starts in the lower chambers of the heart.",
    "F": "A blend of a normal beat and a ventricular beat.",
}


class ECGNet(nn.Module):  # must match the training notebook
    def __init__(self):
        super().__init__()

        def block(i, o):
            return nn.Sequential(nn.Conv1d(i, o, 7, padding=3), nn.BatchNorm1d(o),
                                 nn.ReLU(), nn.MaxPool1d(2))

        self.conv = nn.Sequential(block(1, 32), block(32, 64), block(64, 128),
                                  nn.AdaptiveAvgPool1d(8), nn.Flatten())
        self.head = nn.Sequential(nn.Linear(128 * 8 + 3, 64), nn.ReLU(),
                                  nn.Dropout(0.5), nn.Linear(64, 4))

    def forward(self, x, rr):
        return self.head(torch.cat([self.conv(x), rr], dim=1))


@st.cache_resource
def load():
    ckpt = torch.load("ecgnet_ensemble.pt", map_location="cpu", weights_only=False)
    models = []
    for state in ckpt["states"]:
        m = ECGNet()
        m.load_state_dict(state)
        models.append(m.eval())
    return models, ckpt["mu"], ckpt["sd"], dict(np.load("samples.npz"))


models, mu, sd, data = load()

st.title("ECG beat classifier")
st.warning("Research prototype. Not a diagnostic tool and not for clinical use.")

st.write("This demo looks at **one heartbeat at a time** and suggests its type, "
         "to help a clinician find beats worth reviewing.")

with st.expander("What do the four types mean?", expanded=True):
    for c in CLASSES:
        st.markdown(f"**{NAMES[c]}:** {MEANING[c]}")
    st.markdown("One beat cannot show whether a heart is healthy. If you have chest pain, "
                "fainting or breathlessness, get medical care now.")

i = st.selectbox("Choose a sample beat (unseen test patients)", range(len(data["y"])),
                 format_func=lambda k: f"Beat {k + 1} (record {data['rec'][k]})")

beat = data["X"][i]
x = torch.tensor(beat).reshape(1, 1, -1)
rr = torch.tensor((data["rr"][i] - mu) / sd, dtype=torch.float32).reshape(1, -1)
with torch.no_grad():
    probs = torch.stack([m(x, rr).softmax(1) for m in models]).mean(0)[0].numpy()
pred = CLASSES[probs.argmax()]

fig, ax = plt.subplots(figsize=(8, 3))
ax.plot((np.arange(len(beat)) - 90) / 360, beat)
ax.set_xlabel("Time from R-peak (s)")
ax.set_ylabel("Normalised amplitude")
st.pyplot(fig)

if pred == "N":
    st.info("Model output: Normal. This does not rule out an arrhythmia.")
else:
    st.error(f"Model output: {NAMES[pred]}. Flag for clinician review.")

st.write(f"**What this type means:** {MEANING[pred]}")

st.subheader("Model scores")
for c, p in zip(CLASSES, probs):
    st.progress(float(p), text=f"{NAMES[c]}: {p:.1%}")
st.caption("These scores are not calibrated probabilities.")

if st.checkbox("Show the cardiologist's label"):
    true = CLASSES[data["y"][i]]
    st.write(f"**{NAMES[true]}**: the model is {'correct' if true == pred else 'wrong'}.")

st.caption("On the full test set the model caught 83% of ventricular beats but almost no "
           "supraventricular or fusion beats. Samples here are 10 random beats per class, "
           "so they do not reflect real-world proportions.")
