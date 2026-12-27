
import os
from dotenv import load_dotenv
from tavily import TavilyClient

# Membaca API Key dari file .env
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Memeriksa apakah API Key tersedia
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY tidak ditemukan di file .env")

# Membuat koneksi ke Tavily
client = TavilyClient(api_key=TAVILY_API_KEY)

# Pertanyaan yang akan dicari di internet
query = "Sejarah Gedung Merdeka Bandung dan peranannya dalam Konferensi Asia Afrika 1955"

try:
    print("Sedang mencari informasi di internet...\n")

    # Melakukan pencarian
    response = client.search(query=query)

    # Mengambil hasil pencarian
    results = response.get("results", [])

    if not results:
        print("Tidak ditemukan hasil pencarian.")
    else:
        print(f"Ditemukan {len(results)} sumber informasi.\n")

        for i, result in enumerate(results, start=1):
            print("=" * 60)
            print(f"Sumber {i}")
            print(f"Judul  : {result.get('title', '-')}")
            print(f"URL    : {result.get('url', '-')}")
            print(f"Isi    : {result.get('content', '-')[:700]}")
            print()

    print("Pengujian Tavily berhasil!")

except Exception as e:
    print("Terjadi kesalahan saat menghubungkan dengan Tavily.")
    print(f"Detail error: {e}")
