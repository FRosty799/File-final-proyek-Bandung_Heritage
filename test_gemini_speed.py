
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Membaca API Key
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY tidak ditemukan!")

# Membuat koneksi Gemini
client = genai.Client(api_key=API_KEY)

# Mengukur waktu respons
print("Menguji kecepatan respons Gemini...")

start_time = time.perf_counter()

try:
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input="Balas hanya dengan: Koneksi Gemini berhasil!",
        store=False,
        timeout=30
    )

    answer = interaction.output_text or ""

    elapsed = time.perf_counter() - start_time

    if answer:
        print("\nJawaban Gemini:")
        print(answer)
        print(f"\nWaktu respons: {elapsed:.2f} detik")
        print("\nPengujian Gemini berhasil!")
    else:
        print("\nGemini tidak menghasilkan jawaban.")

except Exception as e:
    elapsed = time.perf_counter() - start_time

    print("\nPengujian Gemini gagal.")
    print("Detail error:", e)
    print(f"Waktu sebelum berhenti: {elapsed:.2f} detik")
