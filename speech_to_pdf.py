import os
import wave
import json
from vosk import Model, KaldiRecognizer
from fpdf import FPDF
import re

# -------------------------------------------
# Function: Simple Capital & Punctuation Fix
# -------------------------------------------
def clean_text_simple(text):
    text = text.strip()

    # Replace multiple spaces
    text = re.sub(r'\s+', ' ', text)

    # Split sentences roughly using '.', '?', '!'
    sentences = re.split(r'(?<=[.?!])\s*', text)

    cleaned_sentences = []
    for s in sentences:
        s = s.strip()
        if len(s) == 0:
            continue

        # Capitalize first letter
        s = s[0].upper() + s[1:] if len(s) > 1 else s.upper()

        # Ensure sentence ends with punctuation
        if s[-1] not in ['.', '?', '!']:
            s += '.'

        cleaned_sentences.append(s)

    # Join back
    return ' '.join(cleaned_sentences)

# -------------------------------------------
# Step 1: Load WAV file
# -------------------------------------------
wav_filename = "12-20-51.wav"
wav_path = os.path.join(os.getcwd(), wav_filename)

if not os.path.exists(wav_path):
    raise FileNotFoundError(f"❌ WAV file not found at: {wav_path}")

wf = wave.open(wav_path, "rb")

# -------------------------------------------
# Step 2: Load Vosk model
# -------------------------------------------
model_path = os.path.join(os.getcwd(), "Model", "vosk-model-en-us-0.22")
if not os.path.exists(model_path):
    raise FileNotFoundError(f"❌ Vosk model not found at: {model_path}")

print("🔁 Loading Vosk model...")
model = Model(model_path)
recognizer = KaldiRecognizer(model, wf.getframerate())

# -------------------------------------------
# Step 3: Speech → Text
# -------------------------------------------
text = ""
print("🎙️ Transcribing audio...")
while True:
    data = wf.readframes(4000)
    if len(data) == 0:
        break
    if recognizer.AcceptWaveform(data):
        result = json.loads(recognizer.Result())
        text += result.get("text", "") + " "

final_result = json.loads(recognizer.FinalResult())
text += final_result.get("text", "")
wf.close()

print("\n📝 RAW TEXT:")
print(text)

# -------------------------------------------
# Step 4: Simple Text Cleanup (No LanguageTool)
# -------------------------------------------
print("\n✨ Applying Simple Capital & Punctuation Fix...")
cleaned_text = clean_text_simple(text)

print("\n✅ CLEANED TEXT:")
print(cleaned_text)

# -------------------------------------------
# Step 5: Generate PDF
# -------------------------------------------
print("\n📄 Generating PDF...")
pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

for line in cleaned_text.split('. '):
    pdf.multi_cell(0, 10, line.strip() + '.')

pdf_output = "Simple_Corrected_Transcript.pdf"
pdf.output(pdf_output)

print(f"\n✅ PDF saved as: {pdf_output}")
