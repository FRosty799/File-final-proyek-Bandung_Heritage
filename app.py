import re
import traceback
from difflib import SequenceMatcher
from urllib.parse import urlsplit, parse_qsl, urlencode

import os

import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai
from pypdf import PdfReader
from source_manager import load_building_sources
from retriever import retrieve_relevant_sources

from building_tools import (
    BUILDING_TOOL,
    get_building_information
)

from function_calling_utils import process_function_call


# ==================================================
# 1. KONFIGURASI APLIKASI
# ==================================================

st.set_page_config(
    page_title="Bandung Heritage",
    page_icon="🏛️",
    layout="centered"
)

BASE_DIR = Path(__file__).resolve().parent
REFERENCES_DIR = BASE_DIR / "references"

load_dotenv(BASE_DIR / ".env")

def get_secret(key: str) -> str | None:
    val = os.getenv(key)
    if val:
        return val
    try:
        if key in st.secrets:
            val = str(st.secrets[key])
            os.environ[key] = val
            return val
    except Exception:
        pass
    return None

GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
TAVILY_API_KEY = get_secret("TAVILY_API_KEY")

#GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
#TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


# ==================================================
# 2. DATA BANGUNAN DAN FILE REFERENSI
# ==================================================


BUILDINGS = {
    "gedung_merdeka": {
        "id": "L1",
        "name": "Gedung Merdeka",
        "file": "Gedung_Merdeka.pdf",
        "aliases": [
            "gedung merdeka",
            "societeit concordia",
            "sociëteit concordia",
            "museum kaa",
            "museum konferensi asia afrika",
            "museum konferensi asia-afrika"
        ]
    },

    "villa_isola": {
        "id": "L2",
        "name": "Villa Isola",
        "file": "Villa_Isola.pdf",
        "aliases": [
            "villa isola",
            "bumi siliwangi"
        ]
    },

    "de_majestic": {
        "id": "L3",
        "name": "De Majestic",
        "file": "De_Majestic.pdf",
        "aliases": [
            "de majestic",
            "concordia bioscoop",
            "majestic bioscoop",
            "new majestic"
        ]
    }
}


TRUSTED_DOMAINS = [
    "mkaa.kemlu.go.id",
    "museum.kemenbud.go.id",
    "kemlu.go.id",
    "bandung.go.id",
    "jabarprov.go.id",
    "upi.edu",
    "itenas.ac.id",
    "neliti.com",
    "antaranews.com",
    "rri.co.id",
    "bandungbergerak.id"
]

# ==================================================
# 3. MEMERIKSA API KEY
# ==================================================

if not GEMINI_API_KEY or not TAVILY_API_KEY:

    st.error(
        "API Key tidak ditemukan. "
        "Periksa kembali file .env."
    )

    st.stop()


# ==================================================
# 4. MEMBUAT KONEKSI API
# ==================================================

@st.cache_resource
def get_clients(gemini_key, tavily_key):

    gemini_client = genai.Client(
        api_key=gemini_key
    )

    tavily_client = TavilyClient(
        api_key=tavily_key
    )

    return gemini_client, tavily_client


gemini_client, tavily_client = get_clients(
    GEMINI_API_KEY,
    TAVILY_API_KEY
)


# ==================================================
# 5. MEMBACA PDF REFERENSI
# ==================================================

@st.cache_data(show_spinner=False)
def load_pdf_text(filename):

    pdf_path = REFERENCES_DIR / filename

    if not pdf_path.exists():

        return "", f"File tidak ditemukan: {filename}"

    try:

        reader = PdfReader(str(pdf_path))

        pages_text = []

        for page in reader.pages:

            page_text = page.extract_text() or ""

            pages_text.append(page_text)

        full_text = "\n".join(pages_text).strip()

        if not full_text:

            return "", f"Tidak ada teks dalam PDF: {filename}"

        return full_text, None

    except Exception as e:

        return "", str(e)



# ==================================================
# 6. MENENTUKAN BANGUNAN YANG DITANYAKAN
# ==================================================

# Kata atau frasa yang menandakan pertanyaan lanjutan
FOLLOW_UP_MARKERS = [
    "gedung tersebut",
    "bangunan tersebut",
    "tempat tersebut",
    "gedung itu",
    "bangunan itu",
    "tempat itu",
    "sejarahnya",
    "perannya",
    "fungsinya",
    "arsitekturnya",
    "arsiteknya",
    "pemiliknya",
    "pemilik awalnya",
    "fungsi awalnya",
    "kapan dibangun",
    "kapan didirikan",
    "perubahan fungsinya",
    "apa keunikannya",
    "bagaimana dengan",
    "setelah itu",
    "pada masa itu",
    "jelaskan lebih lanjut",
    "lebih detail",
]



# ----------------------------------------------
# TAMBAHAN PENANDA PERTANYAAN LANJUTAN
# ----------------------------------------------

FOLLOW_UP_MARKERS.extend([

    # Kata ganti bangunan
    "bangunannya",
    "gedungnya",
    "bangunan ini",
    "gedung ini",
    "bangunan tersebut",
    "gedung tersebut",

    # Bagian dan karakteristik bangunan
    "arsitekturnya",
    "gaya arsitekturnya",
    "lokasinya",
    "letaknya",
    "sejarahnya",
    "fungsinya",
    "pemiliknya",
    "pembangunannya",
    "ukurannya",
    "luasnya",

    # Pertanyaan renovasi
    "pernah direnovasi",
    "sudah direnovasi",
    "kapan direnovasi",
    "pernah dipugar",
    "proses pemugarannya",

    # Pertanyaan lanjutan lainnya
    "bagaimana kondisinya",
    "siapa arsiteknya",
    "siapa pemiliknya",
    "apa fungsi bangunan tersebut",
    
    # Rujukan terhadap peristiwa atau pembahasan sebelumnya
    "peristiwa tersebut",
    "peristiwa itu",
    "konferensi tersebut",
    "konferensi itu",
    "acara tersebut",
    "acara itu",
    "kejadian tersebut",
    "kejadian itu",
    "hal tersebut",
    "hal itu",
    "dampak peristiwa tersebut",
    "pentingnya peristiwa tersebut"

])


# ----------------------------------------------
# NORMALISASI TEKS UNTUK DETEKSI NAMA BANGUNAN
# ----------------------------------------------

def normalize_building_text(text):

    text = str(text).lower()

    text = re.sub(r"[^a-z0-9]+", " ", text)

    return " ".join(text.split())



def is_building_selection_only(question):

    question_text = normalize_building_text(question)

    # Pilihan untuk seluruh bangunan.

    all_building_choices = [
        "semua",
        "semuanya",
        "ketiganya",
        "seluruhnya",
        "seluruh bangunan",
        "semua bangunan",
        "semua gedung"
    ]

    if question_text in all_building_choices:
        return True

    # Memeriksa apakah pengguna hanya mengetik
    # nama atau alias salah satu bangunan.

    for building in BUILDINGS.values():

        for alias in building["aliases"]:

            alias_text = normalize_building_text(alias)

            if question_text == alias_text:
                return True

    return False



# ----------------------------------------------
# DETEKSI NAMA BANGUNAN DENGAN TOLERANSI TYPO
# ----------------------------------------------

def matches_building_alias(question, alias):

    question_text = normalize_building_text(question)
    alias_text = normalize_building_text(alias)

    if not question_text or not alias_text:
        return False

    # 1. Periksa kecocokan nama secara langsung
    if f" {alias_text} " in f" {question_text} ":
        return True

    alias_words = alias_text.split()
    question_words = question_text.split()

    # Hanya menggunakan fuzzy matching untuk
    # alias yang terdiri dari 2–3 kata.
    # Ini mengurangi kemungkinan salah mengenali
    # kata umum yang berdiri sendiri.
    if len(alias_words) < 2 or len(alias_words) > 3:
        return False

    # 2. Membandingkan setiap kata secara terpisah
    window_size = len(alias_words)

    for i in range(
        len(question_words) - window_size + 1
    ):

        candidate_words = question_words[
            i:i + window_size
        ]

        similarities = []

        for original, candidate in zip(
            alias_words,
            candidate_words
        ):

            similarity = SequenceMatcher(
                None,
                original,
                candidate
            ).ratio()

            similarities.append(similarity)

        # Menghitung rata-rata kemiripan kata
        average_similarity = (
            sum(similarities) / len(similarities)
        )

        lowest_similarity = min(similarities)
        highest_similarity = max(similarities)

        # 3. Menentukan apakah nama bangunan cocok
        if (
            average_similarity >= 0.80
            and lowest_similarity >= 0.60
            and highest_similarity >= 0.75
        ):
            return True

    return False



# ----------------------------------------------
# DETEKSI PERTANYAAN TENTANG SEMUA BANGUNAN
# ----------------------------------------------


# ----------------------------------------------
# DETEKSI PERTANYAAN TENTANG SEMUA BANGUNAN
# ----------------------------------------------

def asks_about_all_buildings(question):

    question_text = normalize_building_text(question)

    # 1. Pertanyaan yang secara eksplisit menyebut
    # seluruh atau ketiga bangunan.
    patterns = [
        r"\b(setiap|semua|seluruh|ketiga)\s+(bangunan|gedung)\b",
        r"\b(3|tiga)\s+(bangunan|gedung)\b",
        r"\bmasing\s+masing\s+(bangunan|gedung)\b"
    ]

    for pattern in patterns:

        if re.search(pattern, question_text):
            return True

    # 2. Jawaban singkat setelah chatbot meminta pilihan.
    # Contoh: "semuanya", "ketiganya".
    if re.fullmatch(
        r"(semua|semuanya|ketiganya|seluruhnya)",
        question_text
    ):
        return True

    # 3. Pertanyaan yang meminta identifikasi bangunan
    # dari koleksi Bandung Heritage.
    identification_patterns = [
        r"\b(bangunan|gedung)\s+(apa|mana)(?:\s+saja)?\s+yang\b",
        r"\b(apa|mana)\s+saja\s+(bangunan|gedung)\b"
    ]

    for pattern in identification_patterns:

        if re.search(pattern, question_text):
            return True

    # 4. Pertanyaan yang mengandung perbandingan.
    comparison_markers = [
        "paling",
        "terbesar",
        "terkecil",
        "tertinggi",
        "terendah",
        "terdekat",
        "terjauh",
        "lebih besar",
        "lebih kecil",
        "lebih dekat",
        "lebih jauh",
        "dibandingkan",
        "bandingkan",
        "perbandingan",
        "mana yang"
    ]

    has_building_word = re.search(
        r"\b(bangunan|gedung)\b",
        question_text
    )

    has_comparison = any(
        marker in question_text
        for marker in comparison_markers
    )

    if has_building_word and has_comparison:
        return True

    return False



# ----------------------------------------------
# DETEKSI PERTANYAAN AMBIGU
# ----------------------------------------------


def is_ambiguous_building_question(question):

    question_text = normalize_building_text(question)

    # ----------------------------------------------
    # 1. Nama bangunan di luar cakupan chatbot
    # ----------------------------------------------

    out_of_scope_names = [
        "gedung sate"
    ]

    for name in out_of_scope_names:

        if f" {name} " in f" {question_text} ":
            return False


    # ----------------------------------------------
    # 2. Istilah yang berkaitan dengan bangunan
    # ----------------------------------------------

    building_related_terms = [
        "arsitek",
        "perancang",
        "arsitektur",
        "gaya",
        "fungsi",
        "sejarah",
        "riwayat",
        "lokasi",
        "letak",
        "alamat",
        "pembangunan",
        "dibangun",
        "renovasi",
        "pemugaran",
        "ornamen",
        "karakteristik",
        "ciri",
        "pemilik",
        "material",
        "struktur"
    ]

    # Memeriksa istilah terkait bangunan.
    # startswith juga mengenali variasi kata:
    # arsitek -> arsiteknya
    # fungsi -> fungsinya
    # lokasi -> lokasinya

    words = question_text.split()

    has_building_topic = any(
        word.startswith(term)
        for word in words
        for term in building_related_terms
    )


    # ----------------------------------------------
    # 3. Memeriksa penyebutan bangunan secara umum
    # ----------------------------------------------

    has_building_word = re.search(
        r"\b(bangunan\w*|gedung\w*)\b",
        question_text
    )


    # ----------------------------------------------
    # 4. Memeriksa maksud pertanyaan
    # ----------------------------------------------

    question_intents = [
        "bagaimana",
        "apa",
        "siapa",
        "kapan",
        "dimana",
        "berapa"
    ]

    has_question_intent = any(
        intent in words
        for intent in question_intents
    )


    # ----------------------------------------------
    # 5. Menentukan apakah pertanyaan ambigu
    # ----------------------------------------------

    # Pertanyaan dengan istilah khusus bangunan
    # dianggap relevan dengan domain chatbot.

    if has_building_topic:
        return True

    # Pertanyaan umum tentang suatu bangunan
    # juga perlu meminta klarifikasi.

    return bool(
        has_building_word and has_question_intent
    )




def detect_buildings(question, previous_buildings):

    question_lower = question.lower()

    detected = []


    # 1. Memeriksa nama bangunan.
    for key, building in BUILDINGS.items():

        for alias in building["aliases"]:

            if matches_building_alias(question, alias):

                detected.append(key)
                break

    # Jika nama bangunan ditemukan.
    if detected:
        return detected

    # 2. Memeriksa seluruh bangunan.
    if asks_about_all_buildings(question):

        return list(BUILDINGS.keys())

    # 3. Memeriksa marker pertanyaan lanjutan.
    matched_markers = [
        marker
        for marker in FOLLOW_UP_MARKERS
        if marker in question_lower
    ]

    is_follow_up = bool(matched_markers)

    # 4. Menggunakan bangunan dari percakapan sebelumnya.
    if is_follow_up and previous_buildings:

        print(
            "[CONTEXT DEBUG] KONTEKS BERHASIL DIPERTAHANKAN:",
            previous_buildings
        )

        return previous_buildings

    print("===================================")

    return []



# ----------------------------------------------
# NORMALISASI URL
# ----------------------------------------------

def normalize_source_url(url):

    if not url:
        return ""

    parsed = urlsplit(url.strip())

    domain = parsed.netloc.lower()

    # Menghapus www.
    if domain.startswith("www."):
        domain = domain[4:]

    path = parsed.path.rstrip("/") or "/"

    # Menghapus parameter pelacak
    tracking_params = {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "fbclid",
        "gclid"
    }

    query_params = [
        (key, value)
        for key, value in parse_qsl(parsed.query)
        if key.lower() not in tracking_params
    ]

    query = urlencode(sorted(query_params))

    normalized_url = f"{domain}{path}"

    if query:
        normalized_url += f"?{query}"

    return normalized_url


# ----------------------------------------------
# NORMALISASI TEKS
# ----------------------------------------------

def normalize_source_text(text):

    text = str(text or "").lower()

    # Menghapus URL
    text = re.sub(r"https?://\S+", " ", text)

    # Menghapus karakter yang tidak diperlukan
    text = re.sub(r"[^\w]+", " ", text)

    # Menghapus spasi berlebihan
    text = re.sub(r"\s+", " ", text)

    return text.strip()




# ----------------------------------------------
# MEMBUAT KUMPULAN 5 KATA BERURUTAN
# ----------------------------------------------

def get_ngrams(text, n=5):

    words = normalize_source_text(text).split()

    if len(words) < n:
        return set()

    return {
        tuple(words[i:i+n])
        for i in range(len(words) - n + 1)
    }


# ----------------------------------------------
# DETEKSI ARTIKEL DUPLIKAT
# ----------------------------------------------

def is_duplicate_source(candidate, existing_sources):

    candidate_url = normalize_source_url(
        candidate.get("url", "")
    )

    candidate_title = set(
        normalize_source_text(
            candidate.get("title", "")
        ).split()
    )

    candidate_ngrams = get_ngrams(
        candidate.get("content", "")
    )

    for existing in existing_sources:

        existing_url = normalize_source_url(
            existing.get("url", "")
        )

        existing_title = set(
            normalize_source_text(
                existing.get("title", "")
            ).split()
        )

        existing_ngrams = get_ngrams(
            existing.get("content", "")
        )

        # 1. URL sama
        if candidate_url and candidate_url == existing_url:
            return True

        # 2. Membandingkan kemiripan judul
        common_title = len(
            candidate_title & existing_title
        )

        smaller_title = min(
            len(candidate_title),
            len(existing_title)
        )

        title_similarity = (
            common_title / smaller_title
            if smaller_title > 0
            else 0
        )

        # 3. Membandingkan kemiripan isi artikel
        common_ngrams = len(
            candidate_ngrams & existing_ngrams
        )

        smaller_content = min(
            len(candidate_ngrams),
            len(existing_ngrams)
        )

        content_similarity = (
            common_ngrams / smaller_content
            if smaller_content > 0
            else 0
        )

        # 4. Menentukan apakah artikel merupakan duplikat
        if (
            common_ngrams >= 15
            and content_similarity >= 0.60
        ):
            return True

        if (
            title_similarity >= 0.80
            and common_ngrams >= 8
            and content_similarity >= 0.45
        ):
            return True

    return False



# ==================================================
# 7. MENCARI INFORMASI MENGGUNAKAN TAVILY
# ==================================================

def search_information(question, selected_buildings):

    building_names = [
        BUILDINGS[key]["name"]
        for key in selected_buildings
    ]

    search_query = (
        f"{question} {' '.join(building_names)} Bandung"
    )

    response = tavily_client.search(
        query=search_query,
        search_depth="basic",
        max_results=5,

        # Memprioritaskan sumber terpercaya
        include_domains=TRUSTED_DOMAINS,
        include_domains_mode="prefer",

        # Mengecualikan sumber yang kurang sesuai
        exclude_domains=[
            "instagram.com",
            "facebook.com",
            "tiktok.com",
            "pinterest.com",
            "scribd.com",
            "grokipedia.com"
        ]
    )

    results = response.get("results", [])

    # ------------------------------------------
    # DEDUPLIKASI HASIL PENCARIAN
    # ------------------------------------------

    unique_results = []

    for source in results:

        if is_duplicate_source(source, unique_results):

            continue

        unique_results.append(source)

    # ------------------------------------------
    # MEMBERIKAN ID SETELAH DEDUPLIKASI
    # ------------------------------------------

    for i, source in enumerate(unique_results, start=1):

        source["id"] = f"W{i}"

    return unique_results

# ==================================================
# 8. MENYIAPKAN PROMPT UNTUK GEMINI
# ==================================================

def create_prompt(
    question,
    selected_buildings,
    local_documents,
    web_sources,
    previous_messages
):

    # ----------------------------------------------
    # 1. RIWAYAT PERCAKAPAN
    # ----------------------------------------------

    history = []

    for message in previous_messages[-4:]:

        role = (
            "Pengguna"
            if message["role"] == "user"
            else "Bandung Heritage"
        )

        history_content = str(message.get("content", ""))[:1200]

        # Sitasi dari jawaban sebelumnya tidak dijadikan bukti
        # untuk jawaban baru. Sumber yang sah selalu diberikan
        # kembali melalui konteks RAG pada prompt saat ini.
        if message.get("role") == "assistant":

            history_content = re.sub(
                r"\[(?:GM|VI|DM|W)\s*\d+(?:\s*,\s*(?:GM|VI|DM|W)\s*\d+)*\]",
                "",
                history_content,
                flags=re.IGNORECASE
            )

            history_content = re.sub(
                r"\[referensi tidak tersedia\]",
                "",
                history_content,
                flags=re.IGNORECASE
            )

        history.append(
            f"{role}: {history_content}"
        )

    history_text = "\n".join(history)

    # ----------------------------------------------
    # 2. REFERENSI LOKAL
    # ----------------------------------------------

    local_context = []

    for source in local_documents:

        local_url = source.get("url") or "Tidak tersedia"

        verification_note = source.get(
            "verification_note",
            "Tidak ada catatan verifikasi tambahan."
        )

        local_context.append(
            f"""
[{source['id']}]

Judul: {source['title']}
Penerbit: {source['publisher']}
Tahun: {source['year']}
URL: {local_url}
Keterangan: {source['quality']}

Catatan verifikasi tim:
{verification_note}

Isi ringkasan sumber:
{source['content']}
"""
        )

    local_context_text = "\n".join(local_context)

    # ----------------------------------------------
    # 3. REFERENSI INTERNET
    # ----------------------------------------------

    web_context = []

    for source in web_sources:

        web_context.append(
            f"""
[{source['id']}]
Judul: {source.get('title', 'Tanpa judul')}
URL: {source.get('url', '-')}
Isi: {source.get('content', '')[:900]}
"""
        )

    web_context_text = "\n".join(web_context)

    # ----------------------------------------------
    # 4. DAFTAR ID YANG BOLEH DIGUNAKAN
    # ----------------------------------------------

    # Gunakan ID unik dan urut agar daftar izin konsisten.
    allowed_ids = sorted({
        str(source["id"]).strip().upper()
        for source in local_documents
        if source.get("id")
    } | {
        str(source["id"]).strip().upper()
        for source in web_sources
        if source.get("id")
    })

    allowed_ids_text = (
        ", ".join(allowed_ids)
        if allowed_ids
        else "(tidak ada ID referensi yang tersedia)"
    )

    building_names = [
        BUILDINGS[key]["name"]
        for key in selected_buildings
    ]
    
        # ----------------------------------------------
    # ATURAN KHUSUS DE MAJESTIC
    # ----------------------------------------------

    de_majestic_special_rules = ""

    if "de_majestic" in selected_buildings:

        de_majestic_special_rules = """
========================================
ATURAN KHUSUS KRONOLOGI DE MAJESTIC
========================================

1. Perhatikan bahwa sumber lokal DM1, DM2, dan
   DM3 memiliki catatan tahun yang berbeda.

2. Jangan menganggap tahun 1922, 1925, dan 1926
   merujuk pada peristiwa yang berbeda tanpa
   bukti eksplisit dari sumber.

3. Periksa dengan cermat apakah setiap sumber
   menyebut tahun:
   - Perancangan bangunan.
   - Awal pembangunan fisik.
   - Penyelesaian bangunan.
   - Pembukaan atau peresmian bioskop.
   - Awal kegiatan pemutaran film.
   - Pemutaran film Indonesia pertama.

4. Jika sebuah sumber menyebut tahun 1922
   sebagai tahun pendirian atau pembangunan,
   sampaikan sesuai dengan istilah yang digunakan
   oleh sumber tersebut.

5. Jika sumber menyebut pembangunan dimulai
   pada tahun 1925, jangan mengubahnya menjadi
   tahun penyelesaian atau tahun peresmian.

6. Informasi pemutaran film Loetoeng Kasaroeng
   pada 31 Desember 1926 tidak otomatis
   membuktikan bahwa gedung tersebut baru
   pertama kali digunakan pada tahun 1926.

7. Jika sebuah artikel mengutip arsip koran
   De Preanger-bode tahun 1922, bedakan antara:
   - Isi arsip yang dilaporkan oleh artikel.
   - Dokumen arsip asli yang benar-benar tersedia.

8. Jangan menyatakan bahwa tahun 1922 merupakan
   tahun perancangan dan 1925 merupakan tahun
   pembangunan kecuali sumber secara eksplisit
   mendukung pembagian kronologi tersebut.

9. Jika informasi tahun 1922 dan 1925 masih
   bertentangan, jelaskan kedua versi secara
   terpisah dan nyatakan bahwa kronologi pastinya
   belum dapat dipastikan berdasarkan sumber
   yang tersedia.

10. Perhatikan kemungkinan beberapa artikel
    internet menggunakan pemberitaan atau
    materi sumber yang sama. Jangan menganggap
    pengulangan berita sebagai konfirmasi
    independen.

11. Jangan memaksakan kesimpulan. Akurasi bukti
    lebih penting daripada menghasilkan
    kronologi yang terlihat lengkap.
    
12. Jika dua artikel internet memiliki penulis,
    tanggal, dan isi pemberitaan yang sama atau
    hampir sama, perlakukan sebagai satu sumber
    pemberitaan, bukan dua bukti independen.

13. Jika artikel media melaporkan isi arsip sejarah
    yang tidak tersedia secara langsung, jelaskan
    bahwa informasi tersebut dilaporkan oleh artikel
    tersebut. Jangan mengklaim telah memeriksa
    dokumen arsip aslinya.

14. Gunakan istilah sesuai sumber. Jangan mengubah
    "pertama kali digunakan untuk memutar film
    Loetoeng Kasaroeng" menjadi "gedung pertama
    kali digunakan" atau "diresmikan" apabila
    sumber tidak menyatakan demikian.
    
15. Jika sumber memberikan kronologi yang bertentangan,
    selalu gunakan atribusi seperti "Menurut DM3..."
    atau "W1 melaporkan...". Jangan mengubah klaim
    suatu sumber menjadi fakta sejarah yang sudah
    dipastikan.
"""



    # ----------------------------------------------
    # 5. INSTRUKSI GEMINI
    # ----------------------------------------------

    prompt = f"""
Kamu adalah Bandung Heritage, chatbot AI
yang membahas sejarah bangunan bersejarah
di Kota Bandung.

CAKUPAN:
{", ".join(building_names)}

TUGAS:
Jawab pertanyaan pengguna berdasarkan
ringkasan sumber lokal dan hasil pencarian internet.

========================================
A. ATURAN AKURASI
========================================

1. Gunakan sumber lokal sebagai dasar
   pengetahuan sejarah.

2. Gunakan sumber internet untuk melengkapi
   dan membandingkan informasi.

3. Jangan mengarang fakta, tanggal, tahun,
   nama tokoh, atau nama arsitek.

4. Perhatikan perbedaan antara:
   - Tahun organisasi didirikan.
   - Tahun bangunan mulai dibangun.
   - Tahun bangunan selesai.
   - Tahun bangunan diresmikan.
   - Tahun bangunan mulai digunakan.

5. Jangan menyamakan istilah-istilah tersebut.

6. Jika terdapat perbedaan informasi antar sumber,
   jelaskan masing-masing informasi berdasarkan
   apa yang benar-benar dinyatakan oleh sumber.

7. Jangan membuat penjelasan sendiri untuk
   menyelaraskan informasi yang bertentangan.

8. Bedakan fakta yang dinyatakan secara eksplisit
   oleh sumber dengan interpretasi atau dugaan.

9. Jangan menganggap sebuah dugaan sebagai fakta
   hanya karena penjelasan tersebut masuk akal.

10. Jika bukti yang tersedia belum cukup untuk
    menjelaskan perbedaan informasi, nyatakan
    bahwa perbedaannya belum dapat dipastikan.

11. Bedakan sumber primer dan sumber sekunder.
    Jika sebuah artikel hanya melaporkan isi arsip
    atau dokumen lain, jangan menganggap chatbot
    telah memeriksa dokumen aslinya.

12. Jangan menghitung beberapa artikel dengan isi
    atau asal pemberitaan yang sama sebagai
    beberapa bukti independen.

13. Jangan menganggap sumber pemerintah,
    akademis, atau media otomatis benar.
    Tetap periksa informasi yang benar-benar
    dinyatakan oleh masing-masing sumber.

========================================
B. ATURAN PENGGUNAAN SUMBER
========================================

1. Sumber lokal merupakan ringkasan hasil pengumpulan
   dan analisis dokumen oleh tim Bandung Heritage.

2. Jangan menyebut isi ringkasan sebagai kutipan
   langsung dari dokumen asli.

3. Gunakan judul, penerbit, tahun, dan URL untuk
   memahami asal setiap ringkasan.

4. Perhatikan bahwa beberapa sumber lokal mungkin
   memiliki metadata yang tidak lengkap.

5. Jika sumber lokal hanya mencatat informasi
   secara umum, jangan menambahkan detail
   yang tidak disebutkan.

6. Jangan menganggap dua sumber yang digabung
   dalam satu ringkasan sebagai satu publikasi asli.

========================================
C. ATURAN REFERENSI
========================================

ID referensi yang tersedia:

{allowed_ids_text}

1. Gunakan hanya ID yang tersedia di atas.

2. Referensi lokal memiliki ID GM, VI, atau DM.

3. Referensi internet memiliki ID W.

4. Letakkan ID setelah fakta yang didukungnya.

5. Jika satu kalimat didukung oleh beberapa sumber,
   tulis setiap ID secara terpisah di dalam tanda kurung siku.
   Jangan menggabungkan beberapa ID dalam satu tanda kurung siku.

6. Jangan membuat ID sendiri.

7. Jangan mencantumkan sumber yang tidak mendukung
   informasi pada kalimat tersebut.

8. Jika tidak ada sumber yang mendukung suatu fakta,
   jangan menyajikannya sebagai fakta pasti.

9. Sebelum mencantumkan referensi, cocokkan ID secara
   persis dengan daftar ID referensi yang tersedia.

   Daftar tersebut merupakan daftar tertutup.
   Jangan membuat ID berdasarkan perkiraan, pola,
   atau urutan penomoran referensi.

{de_majestic_special_rules}

========================================
D. ATURAN PENULISAN
========================================

1. Gunakan Bahasa Indonesia yang sederhana.

2. Jawab secara langsung dan terstruktur.

3. Hindari pembukaan yang terlalu panjang.

4. Gunakan poin-poin apabila membantu pembaca.

5. Jangan mengulang informasi yang sama.

6. Gunakan riwayat percakapan untuk memahami
   pertanyaan lanjutan.

========================================

RIWAYAT PERCAKAPAN:
{history_text}

PERTANYAAN PENGGUNA:
{question}

RINGKASAN SUMBER LOKAL:
{local_context_text}

HASIL PENCARIAN INTERNET:
{web_context_text}

========================================
PEMERIKSAAN AKHIR REFERENSI (WAJIB)
========================================

Daftar tertutup ID yang boleh digunakan pada jawaban ini:
{allowed_ids_text}

Sebelum mengirim jawaban, periksa setiap ID di dalam tanda kurung siku.
- Setiap ID harus sama persis dengan salah satu ID pada daftar tertutup di atas.
- Jangan membuat ID baru, menebak nomor, atau melanjutkan pola penomoran.
- Jangan menggunakan ID dari riwayat percakapan jika ID tersebut tidak ada pada daftar saat ini.
- Jika tidak ada sumber yang mendukung suatu kalimat, jangan mencantumkan sitasi.
- Jika tidak ada sumber yang mendukung suatu kalimat, nyatakan keterbatasan sumber tanpa menciptakan sitasi.

ID yang tidak tercantum pada daftar tertutup tidak boleh digunakan,
meskipun pola atau urutannya terlihat masuk akal.

Berikan jawaban yang informatif, akurat,
dan dapat ditelusuri sumbernya.
"""

    return prompt

# ==================================================
# 9. MENGAMBIL TEKS DARI RESPONS GEMINI
# ==================================================

def extract_interaction_text(interaction):

    # Cara pertama: menggunakan output_text
    answer = getattr(interaction, "output_text", None)

    if isinstance(answer, str) and answer.strip():
        return answer.strip()

    # Cara kedua: mengambil teks dari model_output steps
    extracted_parts = []

    steps = getattr(interaction, "steps", None) or []

    for step in steps:

        step_type = getattr(step, "type", None)

        if getattr(step_type, "value", step_type) != "model_output":
            continue

        content_blocks = getattr(step, "content", None) or []

        for block in content_blocks:

            block_type = getattr(block, "type", None)

            if getattr(block_type, "value", block_type) != "text":
                continue

            block_text = getattr(block, "text", None)

            if isinstance(block_text, str) and block_text.strip():
                extracted_parts.append(block_text.strip())

    if extracted_parts:
        return "\n".join(extracted_parts)

    return ""



def get_interaction_field(obj, field, default=None):

    if isinstance(obj, dict):
        return obj.get(field, default)

    return getattr(obj, field, default)


def get_interaction_type(step):

    value = get_interaction_field(step, "type")

    return getattr(value, "value", value)


def should_force_building_function(question, selected_buildings=None):

    if not isinstance(question, str):
        return False

    question = question.lower()

    # ==========================================
    # 1. MEMERIKSA NAMA BANGUNAN
    # ==========================================

    building_aliases = [
        alias.lower()
        for building in BUILDINGS.values()
        for alias in building.get("aliases", [])
    ]

    has_explicit_building = any(
        alias in question
        for alias in building_aliases
    )

    # ==========================================
    # 2. MEMERIKSA KONTEKS BANGUNAN
    # ==========================================

    selected_buildings = selected_buildings or []

    has_context_building = (
        len(selected_buildings) == 1
        and selected_buildings[0] in BUILDINGS
    )

    if not has_explicit_building and not has_context_building:
        return False

    # ==========================================
    # 3. MEMERIKSA JENIS INFORMASI TERSTRUKTUR
    # ==========================================

    # Alamat / lokasi
    address_keywords = [
        "alamat",
        "lokasi",
        "di mana",
        "dimana",
        "letak",
        "terletak di"
    ]

    # Tahun pembangunan
    construction_keywords = [
        "tahun pembangunan",
        "tahun dibangun",
        "tahun pembangunannya",
        "dibangun tahun berapa",
        "tahun berapa dibangun"
    ]

    # Arsitek
    architect_keywords = [
        "arsitek",
        "perancang",
        "dirancang oleh"
    ]

    # Gaya arsitektur
    architecture_keywords = [
        "arsitektur",
        "langgam"
    ]

    # Fungsi asli dan fungsi saat ini
    function_keywords = [
        "fungsi",
        "digunakan sebagai"
    ]

    # Seluruh informasi
    all_information_keywords = [
        "seluruh informasi",
        "semua informasi",
        "informasi lengkap",
        "selengkapnya mengenai",
        "gambaran lengkap"
    ]

    # ==========================================
    # 4. MENDETEKSI PERMINTAAN TAHUN PEMBANGUNAN
    # ==========================================

    asks_construction_year = (
        any(
            keyword in question
            for keyword in construction_keywords
        )
        or (
            "kapan" in question
            and "dibangun" in question
        )
        or (
            "tahun berapa" in question
            and "dibangun" in question
        )
    )

    # ==========================================
    # 5. MEMERIKSA KECOCOKAN INFORMASI
    # ==========================================

    supported_information_keywords = (
        address_keywords
        + architect_keywords
        + architecture_keywords
        + function_keywords
        + all_information_keywords
    )

    asks_supported_information = any(
        keyword in question
        for keyword in supported_information_keywords
    )

    return (
        asks_supported_information
        or asks_construction_year
    )




# ==================================================
# MEMBUAT JAWABAN DENGAN GEMINI
# ==================================================
def generate_answer(prompt, force_function_call=False):

    print("\n[GENERATE ANSWER] Fungsi generate_answer() dipanggil.")

    print(
        "[FUNCTION CALLING] Force Function Call:",
        force_function_call
    )

    # ==================================================
    # 1. INSTRUKSI FUNCTION CALLING
    # ==================================================

    function_instruction = """
Kamu adalah Bandung Heritage, chatbot sejarah
yang berfokus pada Gedung Merdeka, Villa Isola,
dan De Majestic.

Kamu memiliki akses ke fungsi:
get_building_information.

Aturan penggunaan fungsi:

1. Gunakan fungsi tersebut ketika pengguna meminta
   informasi terstruktur seperti alamat, tahun pembangunan,
   arsitek, gaya arsitektur, fungsi asli, atau fungsi saat ini.

2. Gunakan nama bangunan yang sesuai dengan pertanyaan.

3. Jika pengguna meminta seluruh informasi, gunakan
   information_type "all".

4. Gunakan hasil fungsi sebagai dasar jawaban.
   Jangan mengarang informasi yang tidak tersedia.

5. Gunakan ID sumber yang diberikan oleh hasil fungsi
   untuk sitasi dalam jawaban.

6. Jika informasi memiliki perbedaan antarsumber,
   jelaskan perbedaannya dan jangan memilih satu versi
   tanpa dasar yang memadai.

7. Untuk informasi sejarah yang membutuhkan penjelasan
   panjang, gunakan juga konteks referensi RAG yang
   disediakan dalam prompt.

8. Jika Function Calling dan RAG memberikan informasi
   yang saling melengkapi, gabungkan secara hati-hati.

9. Jika tidak ada informasi yang tersedia, jelaskan
   keterbatasan sumber kepada pengguna.

10. Jangan memanggil fungsi untuk pertanyaan di luar
    cakupan Bandung Heritage.
"""

    full_prompt = (
        function_instruction
        + "\n\n"
        + prompt
    )


    # ==================================================
    # 2. PEMANGGILAN GEMINI PERTAMA
    # ==================================================

    # Menyiapkan konfigurasi pemanggilan Gemini.

    request_config = {

        "model": MODEL_NAME,

        "input": full_prompt,

        "tools": [BUILDING_TOOL],

        "store": False,

        "timeout": 30
    }


    # Jika pertanyaan membutuhkan informasi terstruktur,
    # paksa Gemini untuk memanggil fungsi.

    if force_function_call:

        request_config["generation_config"] = {

            "tool_choice": {

                "allowed_tools": {

                    "mode": "any",

                    "tools": [
                        "get_building_information"
                    ]
                }
            }
        }


    # Menjalankan pemanggilan Gemini pertama.

    gemini_start = time.perf_counter()
    
    interaction = gemini_client.interactions.create(
        **request_config
    )

    print(
    "[PERFORMA] Gemini tahap pertama:",
    round(time.perf_counter() - gemini_start, 2),
    "detik"
)

    # Menyimpan seluruh step agar dapat dikirim
    # kembali pada pemanggilan stateless berikutnya.

    history = [
        {
            "type": "user_input",
            "content": [
                {
                    "type": "text",
                    "text": full_prompt
                }
            ]
        }
    ]

    function_source_ids = set()

    # Untuk mencatat apakah Function Calling pernah dijalankan.
    function_was_called = False

    tool_rounds = 0
    max_tool_rounds = 3


    # ==================================================
    # 3. MEMPROSES FUNCTION CALLING
    # ==================================================

    while True:

        current_steps = list(
            getattr(interaction, "steps", None) or []
        )

        # Mempertahankan seluruh step Gemini,
        # termasuk thought dan signature.

        history.extend(current_steps)

        # Mendeteksi function_call.

        function_calls = [
            step
            for step in current_steps
            if get_interaction_type(step) == "function_call"
        ]


        # Jika tidak terdapat function_call,
        # berarti Gemini sudah memberikan jawaban akhir.

        if not function_calls:

            if function_was_called:
                print(
                    "\n[FUNCTION CALLING] "
                    "Gemini berhasil melanjutkan setelah menerima hasil fungsi."
                )
            else:
                print(
                    "\n[FUNCTION CALLING] "
                    "Gemini tidak memanggil fungsi pada pertanyaan ini."
                )

            answer = extract_interaction_text(interaction)

            if not answer:

                raise RuntimeError(
                    "Gemini berhasil dipanggil, "
                    "tetapi teks jawaban kosong."
                )

            return answer, sorted(function_source_ids)


        # Jika ada function_call, berarti Gemini meminta
        # Python menjalankan fungsi tertentu.

        
        function_was_called = True

        print(
            f"\n[FUNCTION CALLING] "
            f"Terdeteksi {len(function_calls)} pemanggilan fungsi."
        )

        # Memeriksa batas maksimal Function Calling.
        if tool_rounds >= max_tool_rounds:
            raise RuntimeError(
                "Batas maksimal Function Calling tercapai."
            )

        tool_rounds += 1

        # Menjalankan setiap Function Call.

        # Menjalankan setiap Function Call.
        for step in function_calls:

            function_name = get_interaction_field(
                step,
                "name"
            )

            raw_arguments = get_interaction_field(
                step,
                "arguments",
                {}
            )

            call_id = get_interaction_field(
                step,
                "id"
            )

            if not call_id:
                raise RuntimeError(
                    "Function call tidak memiliki call_id."
                )

            # Memproses Function Calling melalui helper.
            result, function_arguments, argument_error = (
                process_function_call(
                    function_name,
                    raw_arguments
                )
            )

            print("\n[FUNCTION CALLING] Nama fungsi:")
            print(function_name)

            print("\n[FUNCTION CALLING] Argumen:")
            print(function_arguments)

            # Menampilkan detail jika terjadi error.
            if argument_error is not None:
                print(
                    "[FUNCTION CALLING] Detail error:",
                    argument_error
                )

            # Mengumpulkan ID sumber dari hasil fungsi.
            for fact in result.get("facts", []):

                for source_id in fact.get("sources", []):

                    function_source_ids.add(source_id)

            print("\n[FUNCTION CALLING] Status hasil fungsi:")
            print(result.get("status"))

            print("\n[FUNCTION CALLING] ID sumber:")
            print(
                sorted({
                    source_id
                    for fact in result.get("facts", [])
                    for source_id in fact.get("sources", [])
                })
            )

            # Mengirimkan hasil fungsi SATU KALI.
            history.append(
                {
                    "type": "function_result",
                    "call_id": call_id,
                    "name": function_name,
                    "result": result
                }
            )

        # ==================================================
        # 6. MEMINTA GEMINI MENYUSUN JAWABAN AKHIR
        # ==================================================

        gemini_start = time.perf_counter()

        interaction = gemini_client.interactions.create(

            model=MODEL_NAME,

            input=history,

            tools=[BUILDING_TOOL],

            store=False,

            timeout=30
        )

        print(
            "[PERFORMA] Gemini tahap lanjutan:",
            round(time.perf_counter() - gemini_start, 2),
            "detik"
        )


# ==================================================
# MEMERIKSA VALIDITAS REFERENSI
# ==================================================

def validate_citations(
    answer,
    local_documents,
    web_sources,
    additional_source_ids=None
):

    if not isinstance(answer, str):
        answer = ""

    # Referensi dari retrieval lokal.
    allowed_ids = {
        str(source["id"]).strip().upper()
        for source in local_documents
        if source.get("id")
    }

    # Referensi dari pencarian internet.
    allowed_ids.update(
        str(source["id"]).strip().upper()
        for source in web_sources
        if source.get("id")
    )

    # Referensi yang benar-benar dikembalikan
    # oleh Function Calling.
    allowed_ids.update(
        str(source_id).strip().upper()
        for source_id in (additional_source_ids or [])
        if source_id
    )

    invalid_ids = []

    # Toleran terhadap variasi kapitalisasi dan spasi, tetapi
    # tetap hanya mengenali pola ID referensi yang digunakan aplikasi.
    citation_pattern = re.compile(
        r"\[((?:GM|VI|DM|W)\s*\d+"
        r"(?:\s*,\s*(?:GM|VI|DM|W)\s*\d+)*)\]",
        re.IGNORECASE
    )

    def normalize_citations(match):

        citation_ids = re.split(
            r"\s*,\s*",
            match.group(1)
        )

        valid_citations = []

        for citation_id in citation_ids:

            # Normalisasi, misalnya [vi 1] menjadi VI1.
            citation_id = re.sub(r"\s+", "", citation_id).upper()

            if citation_id in allowed_ids:

                valid_citations.append(
                    f"[{citation_id}]"
                )

            else:

                invalid_ids.append(citation_id)

        if valid_citations:
            return " ".join(valid_citations)

        return "[referensi tidak tersedia]"

    answer = re.sub(
        citation_pattern,
        normalize_citations,
        answer
    )

    # Mendeteksi penggunaan ID dari sistem lama.
    answer = re.sub(
        r"\[L\d+\]",
        "[referensi lama tidak valid]",
        answer
    )

    answer = re.sub(
        r"\[(?:Sumber|Dokumen|Rangkuman Lokal)\s+\d+\]",
        "[referensi tidak tersedia]",
        answer,
        flags=re.IGNORECASE
    )

    return answer, sorted(set(invalid_ids))


# ==================================================
# MENAMPILKAN REFERENSI
# ==================================================

def display_references(
    local_documents,
    web_sources,
    answer
):

    if not isinstance(answer, str):
        answer = ""

    cited_ids = set(
        re.findall(
            r"\[((?:GM|VI|DM|W)\d+)\]",
            answer
        )
    )

    with st.expander("📚 Referensi jawaban"):

        # ------------------------------------------
        # REFERENSI LOKAL
        # ------------------------------------------

        st.markdown("**📄 Referensi lokal**")

        if not local_documents:

            st.caption("Tidak ada referensi lokal.")

        for source in local_documents:

            source_id = source["id"]

            title = source["title"]

            status = (
                "Dikutip dalam jawaban"
                if source_id in cited_ids
                else "Disediakan sebagai referensi"
            )

            st.markdown(
                f"**[{source_id}] {title}**"
            )

            st.caption(
                f"{source['publisher']} | {source['year']}"
            )

            if source.get("url"):

                st.markdown(
                    f"[Buka sumber asli]({source['url']})"
                )

            else:

                st.caption(
                    "URL sumber asli belum tersedia."
                )

            st.caption(status)

        st.divider()

        # ------------------------------------------
        # REFERENSI INTERNET
        # ------------------------------------------

        st.markdown("**🌐 Referensi internet**")

        if not web_sources:

            st.caption("Tidak ada referensi internet.")

        for source in web_sources:

            source_id = source["id"]

            title = source.get(
                "title",
                "Tanpa judul"
            )

            url = source.get("url", "")

            status = (
                "Dikutip dalam jawaban"
                if source_id in cited_ids
                else "Disediakan sebagai referensi"
            )

            if url.startswith("http"):

                st.markdown(
                    f"**[{source_id}] [{title}]({url})**"
                )

            else:

                st.markdown(
                    f"**[{source_id}] {title}**"
                )

            st.caption(status)

        if not cited_ids:

            st.warning(
                "Jawaban belum mencantumkan "
                "ID referensi yang dikenali."
            )



# ==================================================
# 11. INISIALISASI SESSION STATE
# ==================================================

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",

            "content": (
                "Halo! Selamat datang di Bandung Heritage. 🏛️\n\n"
                "Saya siap membantu Anda mengenal sejarah "
                "bangunan bersejarah di Kota Bandung.\n\n"
                "Saat ini saya membahas:\n"
                "- Gedung Merdeka\n"
                "- Villa Isola\n"
                "- De Majestic\n\n"
                "Silakan ajukan pertanyaan!"
            ),

            "local_documents": [],
            "web_sources": [],
            "elapsed": None,
            "search_error": None
        }
    ]


if "active_buildings" not in st.session_state:

    st.session_state.active_buildings = []


# ==================================================
# 12. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🏛️ Bandung Heritage")

    st.write(
        "Chatbot sejarah bangunan bersejarah "
        "di Kota Bandung."
    )

    st.divider()

    st.subheader("Cakupan Informasi")

    for building in BUILDINGS.values():

        st.write(f"• {building['name']}")

    st.divider()

    st.subheader("Dokumen Referensi")

    for building in BUILDINGS.values():

        pdf_path = REFERENCES_DIR / building["file"]

        if pdf_path.exists():

            st.success(building["name"])

        else:

            st.error(
                f"{building['name']}: PDF tidak ditemukan"
            )

    st.divider()

    st.caption(f"Model AI: {MODEL_NAME}")

    st.caption("Search Engine: Tavily")

    st.caption("Knowledge Source: PDF + Internet")

    if st.button(
        "🗑️ Hapus Percakapan",
        use_container_width=True
    ):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Halo! Selamat datang kembali "
                    "di Bandung Heritage. 🏛️\n\n"
                    "Apa yang ingin Anda ketahui?"
                ),
                "local_documents": [],
                "web_sources": [],
                "elapsed": None,
                "search_error": None
            }
        ]

        st.session_state.active_buildings = []

        st.rerun()


# ==================================================
# 13. TAMPILAN UTAMA
# ==================================================

st.title("🏛️ Bandung Heritage")

st.caption(
    "Jelajahi sejarah, arsitektur, dan kisah "
    "bangunan bersejarah Kota Bandung."
)

st.divider()


# ==================================================
# 14. MENAMPILKAN RIWAYAT CHAT
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])
        
        if (
            message["role"] == "assistant"
            and message.get("retrieval_details")
        ):

            with st.expander(
                "🔎 Hasil Retrieval Knowledge Base (BM25)",
                expanded=False
            ):

                st.caption(
                    f"{message['retrieval_selected_chunks']} "
                    f"potongan dipilih dari "
                    f"{message['retrieval_total_chunks']} "
                    f"potongan kandidat."
                )

                for item in message["retrieval_details"]:

                    st.write(
                        f"**{item['building']}** — "
                        f"[{item['source_id']}]"
                    )

                    st.caption(
                        f"Jumlah potongan: {item['chunks']} "
                        f"| Skor relevansi BM25: {item['score']}"
                    )

        if message["role"] == "assistant":

            display_references(
                message.get("local_documents", []),
                message.get("web_sources", []),
                message["content"]
            )

            if message.get("search_error"):

                st.caption(
                    "Catatan: Pencarian internet gagal. "
                    "Jawaban menggunakan referensi lokal."
                )

            if message.get("elapsed") is not None:

                st.caption(
                    f"⏱️ Waktu pemrosesan: "
                    f"{message['elapsed']:.2f} detik"
                )


# ==================================================
# 15. INPUT PERTANYAAN PENGGUNA
# ==================================================

question = st.chat_input(
    "Tanyakan sejarah bangunan di Bandung..."
)


if question:
    # ==========================================
    # LOG AWAL PERTANYAAN
    # ==========================================

    print("\n" + "=" * 70)
    print("[BANDUNG HERITAGE] PERTANYAAN BARU")
    print("[PENGGUNA]", question)

    previous_messages = list(
        st.session_state.messages
    )

    # Menentukan bangunan berdasarkan pertanyaan

    selected_buildings = detect_buildings(
        question,
        st.session_state.active_buildings
    )
    
    # ==========================================
    # MENANGANI PERTANYAAN SETELAH KLARIFIKASI
    # ==========================================

    effective_question = question

    pending_question = st.session_state.get(
        "pending_question"
    )

    # Jika pengguna hanya memilih nama bangunan,
    # gabungkan dengan pertanyaan ambigu sebelumnya.

    if (
        pending_question
        and selected_buildings
        and is_building_selection_only(question)
    ):

        selected_building_names = [
            BUILDINGS[key]["name"]
            for key in selected_buildings
        ]

        building_names = ", ".join(
            selected_building_names
        )

        effective_question = (
            f"{pending_question} tentang {building_names}"
        )

        # Pertanyaan sementara sudah digunakan.

        st.session_state.pending_question = None

    # Jika pengguna memberikan pertanyaan baru
    # yang sudah menyebutkan bangunan.

    elif selected_buildings:

        st.session_state.pending_question = None


    # ==========================================
    # MENYIMPAN PERTANYAAN PENGGUNA
    # ==========================================

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
            "local_documents": [],
            "web_sources": [],
            "elapsed": None,
            "search_error": None
        }
    )

    with st.chat_message("user"):

        st.markdown(question)

    # Memeriksa cakupan pertanyaan

    if not selected_buildings:

    # Memeriksa apakah pertanyaan bersifat ambigu
        if is_ambiguous_building_question(question):

            # Menyimpan pertanyaan sampai pengguna
            # menentukan bangunan yang dimaksud.
            st.session_state.pending_question = question

            answer = (
                "Pertanyaanmu berkaitan dengan bangunan "
                "bersejarah, tetapi belum menyebutkan "
                "bangunan yang dimaksud.\n\n"

                "Bangunan mana yang ingin kamu ketahui?\n\n"

                "- Gedung Merdeka\n"
                "- Villa Isola\n"
                "- De Majestic\n\n"

                "Kamu juga bisa meminta informasi mengenai "
                "ketiga bangunan sekaligus."
            )

        else:

            # Hapus pertanyaan sementara karena
            # pertanyaan baru berada di luar domain.
            st.session_state.pending_question = None

            answer = (
                "Maaf, saya adalah Bandung Heritage dan "
                "saat ini berfokus pada tiga bangunan bersejarah "
                "di Kota Bandung:\n\n"
                "- Gedung Merdeka\n"
                "- Villa Isola\n"
                "- De Majestic\n\n"
                "Silakan ajukan pertanyaan mengenai salah "
                "satu bangunan tersebut."
            )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "local_documents": [],
                "web_sources": [],
                "elapsed": None,
                "search_error": None
            }
        )

        with st.chat_message("assistant"):

            st.markdown(answer)
            
            

    else:

        st.session_state.active_buildings = selected_buildings

        local_documents = []
        retrieved_local_documents = []
        web_sources = []
        search_error = None

        retrieval_elapsed = 0.0

        retrieval_result = {
            "sources": [],
            "query": "",
            "total_chunks": 0,
            "selected_chunks": 0,
            "details": []
        }

        with st.chat_message("assistant"):

            try:

                # ----------------------------------
                # Membaca PDF lokal
                # ----------------------------------

                with st.spinner(
                    "Membaca dokumen sejarah lokal..."
                ):

                    for key in selected_buildings:

                        building = BUILDINGS[key]

                        
                # ----------------------------------
                # MEMBACA SUMBER LOKAL
                # ----------------------------------

                with st.spinner("Membaca referensi sejarah lokal..."):

                    for key in selected_buildings:

                        try:
                            building_sources = load_building_sources(key)

                            local_documents.extend(building_sources)

                        except Exception as e:

                            st.warning(
                                f"Gagal membaca sumber lokal "
                                f"{BUILDINGS[key]['name']}: {e}"
                            )


                            # Tampilkan satu expander setelah semua sumber dibaca
                            if local_documents:

                                with st.expander(
                                    "Sumber Referensi Lokal",
                                    expanded=False
                                ):

                                    for source in local_documents:

                                        st.markdown(
                                            f"**[{source['id']}] {source['title']}**"
                                        )

                                        st.caption(
                                            f"{source['publisher']} | {source['year']}"
                                        )

                                        st.write(source["quality"])
                # ----------------------------------
                # MELAKUKAN RETRIEVAL SUMBER LOKAL
                # MENGGUNAKAN BM25
                # ----------------------------------

                with st.spinner(
                    "Mencari informasi yang relevan dalam knowledge base..."
                ):

                    retrieval_start = time.perf_counter()

                    retrieval_result = retrieve_relevant_sources(
                        question=effective_question,
                        local_documents=local_documents,
                        selected_buildings=selected_buildings,
                        previous_messages=previous_messages,
                        top_k_per_building=5,
                        max_chunks_per_source=2
                    )

                    retrieved_local_documents = (
                        retrieval_result["sources"]
                    )

                    retrieval_elapsed = (
                        time.perf_counter() - retrieval_start
                    )

                # ----------------------------------
                # Mencari informasi internet
                # ----------------------------------

                with st.spinner(
                    "Mencari informasi tambahan di internet..."
                ):

                    search_start = time.perf_counter()

                    try:

                        web_sources = search_information(
                            effective_question,
                            selected_buildings
                        )

                    except Exception as e:

                        search_error = str(e)

                        web_sources = []

                    search_elapsed = (
                        time.perf_counter() - search_start
                    )

                
                # ----------------------------------
                # Memeriksa ketersediaan sumber
                # ----------------------------------

                force_function_call = should_force_building_function(
                    effective_question,
                    selected_buildings
                )

                if (
                    not retrieved_local_documents
                    and not web_sources
                    and not force_function_call
                ):

                    raise ValueError(
                        "Tidak ditemukan sumber yang relevan "
                        "dari knowledge base maupun internet."
                    )

                if search_error:

                    if retrieved_local_documents:

                        st.warning(
                            "Pencarian internet gagal. "
                            "Jawaban menggunakan referensi "
                            "lokal yang relevan."
                        )

                    elif force_function_call:

                        st.warning(
                            "Pencarian internet gagal. "
                            "Sistem akan mencoba menggunakan "
                            "data terstruktur yang tersedia."
                        )


                # ----------------------------------
                # Menyusun prompt Gemini
                # ----------------------------------

                prompt = create_prompt(
                    effective_question,
                    selected_buildings,
                    retrieved_local_documents,
                    web_sources,
                    previous_messages
                )

                # ----------------------------------
                # Menghasilkan jawaban Gemini
                # ----------------------------------

                with st.spinner(
                    "Bandung Heritage sedang menyusun jawaban..."
                ):

                    gemini_start = time.perf_counter()

                    
                    answer, function_source_ids = generate_answer(
                        prompt,
                        force_function_call=force_function_call
                    )

                    answer, invalid_ids = validate_citations(
                        answer,
                        retrieved_local_documents,
                        web_sources,
                        additional_source_ids=function_source_ids
                    )

                    gemini_elapsed = (
                        time.perf_counter() - gemini_start
                    )

                    total_elapsed = (
                        retrieval_elapsed
                        + search_elapsed
                        + gemini_elapsed
                    )

                    if invalid_ids:

                        st.warning(
                            "Gemini menghasilkan ID referensi "
                            "yang tidak tersedia: "
                            + ", ".join(invalid_ids)
                        )

                    # TAMBAHKAN PEMERIKSAAN INI
                    if not answer.strip():
                        raise ValueError(
                            "Jawaban kosong setelah pemeriksaan referensi."
                        )




                # ----------------------------------
                # Menampilkan jawaban
                # ----------------------------------

                st.markdown(answer)
                
                if retrieval_result["details"]:

                    with st.expander(
                        "🔎 Hasil Retrieval Knowledge Base (BM25)",
                        expanded=False
                    ):

                        st.caption(
                            f"{retrieval_result['selected_chunks']} "
                            f"potongan dipilih dari "
                            f"{retrieval_result['total_chunks']} "
                            f"potongan kandidat."
                        )

                        for item in retrieval_result["details"]:

                            st.markdown(
                                f"### {item['building']} — [{item['source_id']}]"
                            )

                            st.caption(
                                f"Jumlah potongan: {item['chunks']} "
                                f"| Skor tertinggi BM25: {item['score']}"
                            )

                            # Menampilkan isi setiap potongan yang dipilih
                            for preview in item["previews"]:

                                st.markdown(
                                    f"**Potongan ke-{preview['chunk_index']}**"
                                )

                                st.caption(
                                    f"Skor BM25: {preview['score']}"
                                )

                                st.write(preview["text"])

                                st.divider()

                display_references(
                    local_documents,
                    web_sources,
                    answer
                )

                st.caption(
                    f"⏱️ Retrieval: {retrieval_elapsed * 1000:.2f} ms"
                    f" | Tavily: {search_elapsed:.2f} detik"
                    f" | Gemini: {gemini_elapsed:.2f} detik"
                    f" | Total: {total_elapsed:.2f} detik"
                )

                # ----------------------------------
                # Menyimpan jawaban
                # ----------------------------------

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "local_documents": local_documents,
                        "web_sources": web_sources,
                        "elapsed": total_elapsed,
                        "search_error": search_error,

                        # Menyimpan hasil retrieval BM25
                        "retrieval_details": retrieval_result.get(
                            "details", []
                        ),

                        "retrieval_total_chunks": retrieval_result.get(
                            "total_chunks", 0
                        ),

                        "retrieval_selected_chunks": retrieval_result.get(
                            "selected_chunks", 0
                        )
                    }
                )

            
            
            except Exception as e:

                # Mencatat detail error di terminal.
                print("\n[ERROR TRACEBACK LENGKAP]")
                print(
                    f"[ERROR] {type(e).__name__}: {e}"
                )
                traceback.print_exc()

                # Pesan yang ditampilkan kepada pengguna.
                error_message = (
                    "Maaf, terjadi kesalahan saat "
                    "memproses pertanyaan Anda.\n\n"
                    "Silakan coba kembali beberapa saat lagi."
                )

                st.error(error_message)

                # Menyimpan pesan error ke riwayat percakapan.
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message,
                        "local_documents": local_documents,
                        "web_sources": web_sources,
                        "elapsed": None,
                        "search_error": search_error
                    }
                )

            # ==========================================
            # LOG AKHIR PERTANYAAN
            # ==========================================

            print("[BANDUNG HERITAGE] PEMROSESAN SELESAI")
            print("=" * 70 + "\n")

