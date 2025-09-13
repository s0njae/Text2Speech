from pdf2image import convert_from_path
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import numpy as np
from pathlib import Path

# === Konfiguration ===
pdf_path = "sms_fuer_dich.pdf"
output_path = "output.txt"
langs = 'deu+eng'  # OCR-Sprachen
dpi = 400  # Hohe Auflösung für bessere OCR

# Datei vorbereiten
Path(output_path).write_text("", encoding="utf-8")

# PDF in Bilder umwandeln
pages = convert_from_path(pdf_path, dpi=dpi)
total_pages = len(pages)


def preprocess_image(page):
    """Bildvorverarbeitung für bessere OCR"""
    # Graustufen
    page = page.convert('L')

    # Kontrast erhöhen
    enhancer = ImageEnhance.Contrast(page)
    page = enhancer.enhance(2.0)

    # Schärfen
    page = page.filter(ImageFilter.SHARPEN)

    # Rauschen reduzieren
    page = page.filter(ImageFilter.MedianFilter(size=3))

    # In OpenCV umwandeln für Deskew
    open_cv_image = np.array(page)

    # Prüfen, ob Bild schon Graustufen ist
    if len(open_cv_image.shape) == 2:
        gray = open_cv_image
    else:
        gray = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2GRAY)

    coords = np.column_stack(np.where(gray > 0))
    if len(coords) > 0:
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
        (h, w) = gray.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(open_cv_image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        page = Image.fromarray(rotated)

    return page


# OCR pro Seite
for i, page in enumerate(pages, start=1):
    page = preprocess_image(page)
    text = pytesseract.image_to_string(page, lang=langs)

    # Text speichern
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(text + "\n\n")

    progress = (i / total_pages) * 100
    print(f"Seite {i}/{total_pages} verarbeitet ({progress:.1f}%)")

print(f"\nFertig! Text gespeichert in '{output_path}'")