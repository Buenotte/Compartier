import ssl
import torch
import os
import soundfile as sf

ssl._create_default_https_context = ssl._create_unverified_context

print("Lade Silero TTS Modell (einmalig)...")
device = torch.device('cpu')

model, example_text = torch.hub.load(
    repo_or_dir='snakers4/silero-models',
    model='silero_tts',
    language='ru',
    speaker='v4_ru',
    trust_repo=True
)
model.to(device)

print("Modell geladen. Verfügbare Sprecher:")
print(model.speakers)

# Test mit Betonungszeichen +
test_sentences = {
    "test_silero_gryazi_plus": "Россия лежала в гряз+и, окровавленная, растерянная.",
    "test_silero_original": "Россия лежала в грязи, окровавленная, растерянная."
}

output_dir = "C:\\Projekte\\Compartier\\scratch\\stress_tests"
os.makedirs(output_dir, exist_ok=True)

speaker = 'baya'  # Weibliche Stimme; für männlich: 'aidar' oder 'eugene'
sample_rate = 48000
put_accent = True
put_yo = True

for name, text in test_sentences.items():
    output_path = os.path.join(output_dir, f"{name}.wav")
    print(f"Generating {name}...")
    audio = model.apply_tts(
        text=text,
        speaker=speaker,
        sample_rate=sample_rate,
        put_accent=put_accent,
        put_yo=put_yo
    )
    sf.write(output_path, audio.numpy(), sample_rate)
    print(f"  -> Saved to {output_path}")

print("Fertig!")
