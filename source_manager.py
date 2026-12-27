
import re
from pathlib import Path
from pypdf import PdfReader


# ==================================================
# 1. LOKASI FOLDER
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
REFERENCES_DIR = BASE_DIR / "references"


# ==================================================
# 2. DATA BANGUNAN
# ==================================================

BUILDING_FILES = {
    "gedung_merdeka": "Gedung_Merdeka.pdf",
    "villa_isola": "Villa_Isola.pdf",
    "de_majestic": "De_Majestic.pdf"
}


# ==================================================
# 3. KATALOG SUMBER ASLI
# ==================================================

SOURCE_CATALOG = {

    # ----------------------------------------------
    # GEDUNG MERDEKA
    # ----------------------------------------------

    "gedung_merdeka": [

        {
            "section": 1,
            "id": "GM1",
            "title": "Gedung Merdeka sebagai Objek Wisata di Kota Bandung",
            "publisher": "Penelitian akademis, tersedia melalui Neliti",
            "year": "Data lapangan sekitar 2011–2012; tahun publikasi tidak dipastikan",
            "url": "https://media.neliti.com/media/publications/291854-gedung-merdeka-sebagai-objek-wisata-di-k-ec15e2e6.pdf",
            "quality": "Penelitian akademis; identitas penulis belum lengkap"
        },

        {
            "section": 2,
            "id": "GM2",
            "title": "Gedung Merdeka - Wikipedia dan rujukan Museum KAA",
            "publisher": "Wikipedia bahasa Indonesia dan Asian-African Museum",
            "year": "Tidak dicantumkan",
            "url": "https://id.wikipedia.org/wiki/Gedung_Merdeka",
            "quality": "Sumber sekunder; informasi museum dalam rangkuman tidak dipisahkan sepenuhnya"
        },

        {
            "section": 3,
            "id": "GM3",
            "title": "Menelusuri Jejak Sejarah Konferensi Asia Afrika di Gedung Merdeka Bandung",
            "publisher": "Pemerintah Kota Bandung",
            "year": "2024",
            "url": "https://www.bandung.go.id/citizen/detail/550/menelusuri-jejak-sejarah-konferensi-asia-afrika-di-gedung-merdeka-bandung-1717843612",
            "quality": "Publikasi resmi pemerintah"
        },

        {
            "section": 4,
            "id": "GM4",
            "title": "Jejak Societeit Concordia di Bandung",
            "publisher": "Gusti Reynaldi Cakramurti, Prosiding Seminar Heritage IPLBI",
            "year": "2017",
            "url": "https://doi.org/10.32315/sem.1.a345",
            "quality": "Prosiding ilmiah akademis"
        }
    ],


    # ----------------------------------------------
    # VILLA ISOLA
    # ----------------------------------------------

    "villa_isola": [

        {
            "section": 1,
            "id": "VI1",
            "title": "Keputusan Wali Kota Bandung Nomor 646/Kep.381-Disbudpar/2026",
            "publisher": "Pemerintah Kota Bandung",
            "year": "13 Januari 2026",
            "url": "https://jdih.dprd.bandung.go.id/pdf/jdih/2026/2026Kepwal646-381.pdf",
            "quality": "Dokumen hukum resmi pemerintah"
        },

        {
            "section": 2,
            "id": "VI2",
            "title": "Story of Villa Isola / Sejarah Isola-Gedung Partere Bumi Siliwangi",
            "publisher": "Program Studi Arsitektur Universitas Pendidikan Indonesia",
            "year": "Tidak dicantumkan",
            "url": "https://arsitektur.upi.edu/story-of-villa-isola/",
            "quality": "Sumber akademik universitas"
        },

        {
            "section": 3,
            "id": "VI3",
            "title": "Menilik Sejarah Villa Isola Bandung",
            "publisher": "Diskominfo Kota Bandung",
            "year": "Tidak dicantumkan",
            "url": "https://www.bandung.go.id/news/read/6735/menilik-sejarah-villa-isola-bandung",
            "quality": "Publikasi resmi pemerintah"
        }
    ],


    # ----------------------------------------------
    # DE MAJESTIC
    # ----------------------------------------------

    
"de_majestic": [

    {
        "section": 1,
        "id": "DM1",
        "title": "Karakteristik Fasad Gedung De Majestic Braga Karya C.P. Wolff Schoemaker",
        "publisher": "Meta Riany, Rio Nuryadi, Ilham Apriyandi, dan Aidil Akbar - Itenas",
        "year": "Agustus 2021",
        "url": "https://ejurnal.itenas.ac.id/index.php/terracotta/article/download/4710/2574",
        "quality": "Jurnal ilmiah akademis TERRACOTTA",
        "verification_note": (
            "Artikel Itenas secara eksplisit menyebutkan pada "
            "bagian Pendahuluan bahwa De Majestic didirikan "
            "pada tahun 1922. Pada bagian Kesimpulan, rentang "
            "1922–1925 digunakan untuk menjelaskan periode "
            "kedua karya C.P. Wolff Schoemaker. Bedakan kedua "
            "pernyataan tersebut. Artikel menggunakan data "
            "sekunder dan penulis menyatakan tidak dapat "
            "melakukan peninjauan langsung ke lokasi. Oleh "
            "karena itu, tahun 1922 merupakan klaim yang "
            "dicatat dalam jurnal akademis, bukan verifikasi "
            "primer mandiri."
        ),
    },

    {
        "section": 2,
        "id": "DM2",
        "title": "Laporan Pendataan Bangunan Cagar Budaya Kota Bandung: De Majestic",
        "publisher": "Kelompok 3, Universitas Kebangsaan Republik Indonesia (UKRI)",
        "year": "Tahun akademik 2023/2024",
        "url": "https://id.scribd.com/document/712947502/LAPORAN-KEL-2-DE-MAJESTIC",
        "quality": "Laporan akademis; salinan dokumen tersedia melalui Scribd",
        "verification_note": (
            "Laporan UKRI mencatat tahun pembangunan 1922, "
            "tetapi bagian deskripsinya juga menyebut variasi "
            "1920/1922. Perlakukan informasi ini sebagai klaim "
            "dalam laporan akademis tersebut, bukan sebagai "
            "bukti primer yang sudah terverifikasi."
        )
    },

    {
        "section": 3,
        "id": "DM3",
        "title": "Gedung De Majestic Jadi Pusat Seni dan Budaya Jabar",
        "publisher": "Humas Jawa Barat / Bappeda Jawa Barat",
        "year": "11 September 2019",
        "url": "https://bappeda.jabarprov.go.id/gedung-de-majestic-jadi-pusat-seni-dan-budaya-jabar/",
        "quality": "Publikasi resmi pemerintah",
        "verification_note": (
            "Sumber menyebut pembangunan gedung dimulai pada "
            "tahun 1925. Tanggal 31 Desember 1926 secara khusus "
            "berkaitan dengan pemutaran film Indonesia "
            "Loetoeng Kasaroeng. Jangan menyimpulkan bahwa "
            "gedung baru pertama kali digunakan pada tahun 1926."
        )
    },
    
    
    {
        "section": 4,
        "id": "DM4",
        "title": "Keputusan Wali Kota Bandung Nomor 646/Kep.375-Disbudpar/2026 tentang Penetapan Status Bangunan De Majestic sebagai Bangunan Cagar Budaya",
        "publisher": "Pemerintah Kota Bandung",
        "year": "7 Januari 2026",
        "url": "https://jdih.bandung.go.id/media/04466b35-c836-40e8-bcf0-b3fc2d1bbca2?download=true",
        "quality": "Dokumen resmi pemerintah daerah, dilengkapi lampiran identitas dan riwayat bangunan",
        "verification_note": (
            "Dokumen resmi ini mencatat tahun pembuatan/"
            "pembangunan De Majestic sebagai tahun 1922. "
            "Lampirannya juga menjelaskan pembukaan Bioskop "
            "Concordia pada 1 Oktober 1922 berdasarkan koran "
            "De Preanger-bode edisi 2 Oktober 1922. "
            "Catatan ini merupakan informasi resmi pemerintah "
            "tahun 2026. Namun, dokumen ini tidak menjelaskan "
            "secara eksplisit mengapa plakat dan publikasi "
            "Bappeda tahun 2019 mencantumkan tahun 1925."
        ),
        "content": (
            "Keputusan Wali Kota Bandung Nomor "
            "646/Kep.375-Disbudpar/2026, ditetapkan "
            "7 Januari 2026, tentang penetapan De Majestic "
            "sebagai Bangunan Cagar Budaya. Lampiran "
            "mencatat tahun pembuatan/pembangunan 1922. "
            "Deskripsi menyebut De Majestic dibangun tahun "
            "1922 dengan arsitektur Art Deco karya "
            "Wolff Schoemaker. Bagian sejarah mencatat "
            "pembukaan Bioskop Concordia pada 1 Oktober "
            "1922 berdasarkan koran De Preanger-bode "
            "edisi 2 Oktober 1922. Lampiran juga mencatat "
            "pemutaran Loetoeng Kasaroeng pada 31 Desember "
            "1926 hingga 6 Januari 1927."
        )
    }
],

}


# ==================================================
# 4. MEMBACA TEKS PDF
# ==================================================

def read_pdf(filename):

    pdf_path = REFERENCES_DIR / filename

    if not pdf_path.exists():

        raise FileNotFoundError(
            f"File tidak ditemukan: {pdf_path}"
        )

    reader = PdfReader(str(pdf_path))

    pages = []

    for page in reader.pages:

        pages.append(
            page.extract_text() or ""
        )

    return "\n".join(pages)


# ==================================================
# 5. MEMISAHKAN BAGIAN BERDASARKAN SUMBER
# ==================================================



# ==================================================
# 5. MEMBERSIHKAN DAN MEMISAHKAN BAGIAN SUMBER
# ==================================================


def clean_source_content(section_text):

    # ----------------------------------------------
    # A. Menghapus ringkasan checklist di akhir sumber
    # ----------------------------------------------

    checklist_pattern = re.compile(
        r"(?im)^[^\w\r\n]*(?:"
        r"Checklist[ \t]+yang[ \t]+(?:Masih[ \t]+)?BELUM[ \t]+ADA"
        r"|Ringkasan[ \t]+(?:Komparatif[ \t]+)?Checklist"
        r")\b.*$"
    )

    checklist_match = checklist_pattern.search(section_text)

    if checklist_match:

        section_text = section_text[
            :checklist_match.start()
        ].strip()


    # ----------------------------------------------
    # B. Menghapus bagian F (metadata sumber)
    # ----------------------------------------------

    metadata_pattern = re.compile(
        r"(?im)^[ \t]*F\.[ \t]*Informasi[ \t]+Sumber[ \t]+Dokumen\b"
    )

    metadata_matches = list(
        metadata_pattern.finditer(section_text)
    )

    # Diproses dari belakang agar posisi teks
    # sebelumnya tidak berubah.

    for match in reversed(metadata_matches):

        remaining_text = section_text[match.end():]

        # Mencari bagian A-E berikutnya.
        # Ini menangani PDF yang menempatkan F
        # sebelum ataupun sesudah materi utama.

        next_heading = re.search(
            r"(?im)^[ \t]*[A-E]\.[ \t]+",
            remaining_text
        )

        if next_heading:

            end = match.end() + next_heading.start()

        else:

            end = len(section_text)

        section_text = (
            section_text[:match.start()]
            + section_text[end:]
        )


    # ----------------------------------------------
    # C. Menghapus item evaluasi yang belum tersedia
    # ----------------------------------------------

    lines = section_text.splitlines()

    cleaned_lines = []

    skipping_missing_bullet = False

    # Mengenali baris bullet atau daftar.
    bullet_pattern = re.compile(
        r"^\s*(?:[•●▪◦*+\-]|\+|o(?=\s)|\d+[.)])\s*"
    )

    # Mengenali informasi yang belum tersedia.
    missing_pattern = re.compile(
        r"\[\s*\]"
        r"|\[\s*BELUM\s+ADA\s+INFORMASI[^\]]*\]"
        r"|\bBELUM\s+ADA\s+INFORMASI\b",
        re.IGNORECASE
    )

    heading_pattern = re.compile(
        r"^\s*[A-E]\.\s+"
    )

    for line in lines:

        # Mengakhiri mode penghapusan ketika
        # memasuki bagian baru A-E.

        if heading_pattern.match(line):

            skipping_missing_bullet = False

        is_bullet = bool(
            bullet_pattern.match(line)
        )

        if is_bullet:

            # Jika bullet berisi anotasi informasi
            # yang belum tersedia, buang seluruh item.

            skipping_missing_bullet = bool(
                missing_pattern.search(line)
            )

            if skipping_missing_bullet:

                continue

        elif skipping_missing_bullet:

            # Menghapus kelanjutan baris dari
            # item evaluasi yang sedang dibuang.

            continue

        cleaned_lines.append(line)


    # ----------------------------------------------
    # D. Menghapus tanda centang [x] dan [ ]
    # ----------------------------------------------

    cleaned_text = "\n".join(cleaned_lines)

    cleaned_text = re.sub(
        r"\[\s*x\s*\]\s*",
        "",
        cleaned_text,
        flags=re.IGNORECASE
    )

    cleaned_text = re.sub(
        r"\[\s*\]\s*",
        "",
        cleaned_text
    )

    return cleaned_text.strip()


def split_source_sections(text):

    # Mengenali judul:
    # 1. Dokumen 1:
    # 2. Dokumen:
    # 1. Analisis File:

    heading_pattern = re.compile(
        r"(?m)^[ \t]*(\d+)\.[ \t]*"
        r"(Dokumen(?:[ \t]+\d+)?|Analisis File):"
        r"[ \t]*(.*)$"
    )

    headings = list(
        heading_pattern.finditer(text)
    )

    if not headings:

        raise ValueError(
            "Judul bagian sumber tidak ditemukan dalam PDF."
        )

    sections = {}

    for index, heading in enumerate(headings):

        section_number = int(heading.group(1))

        start = heading.end()

        if index + 1 < len(headings):

            end = headings[index + 1].start()

        else:

            end = len(text)

        section_text = text[start:end].strip()

        # Membersihkan materi sebelum dimasukkan
        # ke dalam knowledge base RAG.

        section_text = clean_source_content(
            section_text
        )

        sections[section_number] = section_text

    return sections

# ==================================================
# 6. MENGAMBIL SUMBER BERDASARKAN BANGUNAN
# ==================================================



def load_building_sources(building_key):

    if building_key not in BUILDING_FILES:

        raise ValueError(
            f"Bangunan tidak dikenal: {building_key}"
        )

    filename = BUILDING_FILES[building_key]

    # Membaca PDF
    pdf_text = read_pdf(filename)

    # Memisahkan setiap sumber
    sections = split_source_sections(pdf_text)

    # Mengambil metadata sumber
    catalog = SOURCE_CATALOG[building_key]

    sources = []

    for metadata in catalog:

        section_number = metadata["section"]

        # Mencoba mengambil isi sumber dari PDF
        content = sections.get(section_number, "")

        # Jika tidak ditemukan di PDF,
        # gunakan isi yang disimpan langsung di SOURCE_CATALOG
        if not content:

            content = metadata.get("content", "")

        # Jika tetap tidak ditemukan, tampilkan error
        if not content:

            raise ValueError(
                f"Isi sumber {metadata['id']} tidak ditemukan."
            )

        # Menggabungkan metadata dan isi sumber
        source = metadata.copy()

        source["content"] = content

        sources.append(source)

    return sources

