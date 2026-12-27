
import os
from dotenv import load_dotenv
from google import genai

# Membaca API Key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API Key tidak ditemukan di .env")

# Membuat koneksi Gemini
client = genai.Client(api_key=api_key)

# Mengirim pertanyaan tanpa Google Search
response = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Balas hanya dengan: Koneksi Gemini berhasil!"
)

print(response.output_text)