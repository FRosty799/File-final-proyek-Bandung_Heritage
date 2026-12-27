
import os
from pathlib import Path

from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai


# ==========================================
# 1. MEMBACA API KEY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY tidak ditemukan di .env")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY tidak ditemukan di .env")


# ==========================================
# 2. MEMBUAT KONEKSI API
# ==========================================

tavily_client = TavilyClient(api_key=TAVILY_API_KEY)
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# 3. PERTANYAAN PENGGUNA
# ==========================================

question = (
    "Jelaskan sejarah awal Gedung Merdeka Bandung "
    "dan perannya dalam Konferensi Asia Afrika 1955."
)


# ==========================================
# 4. MENCARI INFORMASI DENGAN TAVILY
# ==========================================

print("\nSedang mencari informasi menggunakan Tavily...")

try:
    search_response = tavily_client.search(
    query=question,
    search_depth="basic",
    max_results=5
)

    results = search_response.get("results", [])

    if not results:
        raise ValueError("Tidak ditemukan sumber informasi.")

    print(f"Berhasil menemukan {len(results)} sumber.")

except Exception as e:
    print("\nTerjadi kesalahan pada Tavily:")
    print(e)
    raise SystemExit


# ==========================================
# 5. MENYUSUN HASIL PENCARIAN
# ==========================================

source_context = []

for i, result in enumerate(results, start=1):

    title = result.get("title", "Tanpa judul")
    url = result.get("url", "-")
    content = result.get("content", "")

    source_text = f"""
[Sumber {i}]
Judul: {title}
URL: {url}
Isi: {content[:500]}
"""

    source_context.append(source_text)


search_context = "\n".join(source_context)


# ==========================================
# 6. MEMBUAT PROMPT UNTUK GEMINI
# ==========================================

prompt = f"""
Kamu adalah Bandung Heritage, chatbot yang membahas
sejarah bangunan bersejarah di Kota Bandung.

Cakupan utama:
1. Gedung Merdeka
2. Villa Isola
3. De Majestic

Tugasmu adalah menjawab pertanyaan berdasarkan
informasi hasil pencarian internet yang diberikan.

ATURAN MENJAWAB:

1. Gunakan bahasa Indonesia yang sederhana dan jelas.
2. Utamakan informasi dari situs pemerintah,
   museum resmi, universitas, dan publikasi akademik.
3. Gunakan media berita terpercaya sebagai sumber pendukung.
4. Jangan menjadikan media sosial atau dokumen
   unggahan bebas sebagai rujukan utama.
5. Jangan mengarang fakta yang tidak ditemukan.
6. Jika terdapat informasi yang bertentangan,
   jelaskan bahwa terdapat perbedaan informasi.
7. Cantumkan nomor sumber seperti [Sumber 1]
   pada informasi yang relevan.
8. Jika informasi tidak cukup, sampaikan dengan jujur.

PERTANYAAN PENGGUNA:
{question}

HASIL PENCARIAN INTERNET:
{search_context}

Susun jawaban yang informatif dan mudah dipahami.
"""



# ==========================================
# 7. MEMBUAT JAWABAN DENGAN GEMINI
# ==========================================

import time

print("\nGemini sedang menyusun jawaban...\n")

start_time = time.perf_counter()

try:
    interaction = gemini_client.interactions.create(
        model=MODEL_NAME,
        input=prompt,
        store=False,
        timeout=30
    )

    answer = interaction.output_text or ""

    if not answer:
        raise ValueError("Gemini tidak menghasilkan jawaban.")

except Exception as e:
    print("\nTerjadi kesalahan pada Gemini:")
    print(f"Detail error: {e}")
    raise SystemExit(1)

elapsed_time = time.perf_counter() - start_time

print("=" * 60)
print("JAWABAN BANDUNG HERITAGE")
print("=" * 60)

print(answer)

print(f"\nWaktu respons Gemini: {elapsed_time:.2f} detik")



# ==========================================
# 8. MENAMPILKAN DAFTAR REFERENSI
# ==========================================

print("\n" + "=" * 60)
print("DAFTAR REFERENSI")
print("=" * 60)

for i, result in enumerate(results, start=1):

    print(f"\n[Sumber {i}]")
    print("Judul:", result.get("title", "-"))
    print("URL:", result.get("url", "-"))

print("\nPengujian Tavily + Gemini berhasil!")
