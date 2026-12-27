
from pathlib import Path
from pypdf import PdfReader


# Lokasi folder proyek
BASE_DIR = Path(__file__).resolve().parent
REFERENCES_DIR = BASE_DIR / "references"


# Daftar PDF yang akan diperiksa
PDF_FILES = {
    "Gedung Merdeka": "Gedung_Merdeka.pdf",
    "Villa Isola": "Villa_Isola.pdf",
    "De Majestic": "De_Majestic.pdf"
}


print("=" * 60)
print("PENGUJIAN PEMBACAAN PDF BANDUNG HERITAGE")
print("=" * 60)


for building, filename in PDF_FILES.items():

    pdf_path = REFERENCES_DIR / filename

    print(f"\nMemeriksa: {building}")

    # Memeriksa keberadaan file
    if not pdf_path.exists():
        print("ERROR: File PDF tidak ditemukan!")
        print(f"Lokasi: {pdf_path}")
        continue

    try:
        # Membaca PDF
        reader = PdfReader(str(pdf_path))

        # Mengambil teks setiap halaman
        extracted_text = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            extracted_text.append(page_text)

        full_text = "\n".join(extracted_text).strip()

        print(f"Jumlah halaman : {len(reader.pages)}")
        print(f"Jumlah karakter: {len(full_text)}")

        if full_text:
            print("Status         : BERHASIL")

            print("\nContoh isi dokumen:")
            print(full_text[:400])

        else:
            print("Status         : TEKS TIDAK DITEMUKAN")

    except Exception as e:
        print("ERROR saat membaca PDF:")
        print(e)


print("\n" + "=" * 60)
print("PENGUJIAN PDF SELESAI")
print("=" * 60)
