''''

import pdfplumber
from gtts import gTTS
from pydub import AudioSegment
import pytesseract
from pdf2image import convert_from_path
import os

pdf_path = "sms_fuer_dich.pdf"
output_file = "sms_fuer_dich.mp3"
lang = "de"  # Deutsch
chunk_size = 4500  # max Zeichen pro gTTS Chunk

# --- Schritt 1: PDF Text extrahieren ---
text = ""
with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

# --- Schritt 2: Falls PDF keine Textseiten enthält, OCR verwenden ---
if not text.strip():
    print("Keine Textseiten gefunden, OCR wird verwendet...")
    pages = convert_from_path(pdf_path)
    for page in pages:
        page_text = pytesseract.image_to_string(page, lang="deu")
        if page_text:
            text += page_text + "\n"

if not text.strip():
    raise ValueError("Kein Text gefunden! PDF enthält weder Text noch lesbare Bilder.")

# --- Schritt 3: Text in Chunks aufteilen ---
def split_text(text, max_chars=chunk_size):
    paragraphs = text.split("\n")
    chunks = []
    current_chunk = ""
    for para in paragraphs:
        if len(current_chunk) + len(para) + 1 <= max_chars:
            current_chunk += para + " "
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para + " "
    if current_chunk:
        chunks.append(current_chunk.strip())
    return [c for c in chunks if c.strip()]  # leere Chunks entfernen

chunks = split_text(text)

# --- Schritt 4: Jeden Chunk mit gTTS in MP3 konvertieren und zusammenführen ---
combined = AudioSegment.empty()

for i, chunk in enumerate(chunks):
    print(f"Verarbeite Chunk {i+1}/{len(chunks)}...")
    tts = gTTS(text=chunk, lang=lang)
    temp_file = f"chunk_{i}.mp3"
    tts.save(temp_file)
    combined += AudioSegment.from_mp3(temp_file)
    os.remove(temp_file)  # temporäre Datei löschen

# --- Schritt 5: Gesamtes Audio speichern ---
combined.export(output_file, format="mp3")
print(f"Fertig! Audio gespeichert als {output_file}")

''''
