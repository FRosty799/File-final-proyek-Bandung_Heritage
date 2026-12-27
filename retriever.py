"""Retrieval berbasis BM25 untuk knowledge base Bandung Heritage.

Modul ini tidak membutuhkan layanan eksternal atau library tambahan.
Dokumen sumber dipecah menjadi beberapa potongan, diberi skor relevansi
terhadap pertanyaan, lalu dikelompokkan kembali berdasarkan ID sumber
agar sitasi GM/VI/DM tetap dapat digunakan.
"""

from collections import Counter, defaultdict
import math
import re


BUILDING_INFO = {
    "gedung_merdeka": {"prefix": "GM", "name": "Gedung Merdeka"},
    "villa_isola": {"prefix": "VI", "name": "Villa Isola"},
    "de_majestic": {"prefix": "DM", "name": "De Majestic"},
}

# Kata umum yang tidak banyak membantu menentukan relevansi dokumen.
STOP_WORDS = {
    "apa", "apakah", "bagaimana", "berapa", "siapa", "kapan",
    "dimana", "di", "ke", "dari", "yang", "dan", "atau", "untuk",
    "pada", "dengan", "ini", "itu", "tersebut", "adalah", "merupakan",
    "sebuah", "saja", "saat", "ketika", "oleh", "dalam", "karena",
    "masih", "sudah", "pernah", "bisa", "dapat", "lebih", "kurang",
    "ada", "tidak", "bukan", "mengenai", "tentang", "sebagai",
    "berdasarkan", "sumber", "bangunan", "gedung",
}

# Ekspansi istilah sederhana untuk variasi kosakata Bahasa Indonesia.
# Istilah asli tetap dipakai; sinonim hanya membantu pencarian.
QUERY_SYNONYMS = {
    "arsitek": ["perancang", "dirancang", "arsitektur"],
    "arsitekturnya": ["arsitektur", "langgam", "gaya"],
    "arsitektur": ["arsitek", "perancang", "langgam"],
    "arsiteknya": ["arsitek", "perancang", "dirancang"],
    "gaya": ["arsitektur", "langgam", "art deco", "indische"],
    "membangun": ["dibangun", "pembangunan", "didirikan", "pendiri"],
    "pembangun": ["dibangun", "pembangunan", "didirikan", "pendiri"],
    "dibangun": ["pembangunan", "didirikan", "membangun"],
    "didirikan": ["pembangunan", "dibangun", "pendiri"],
    "pembangunan": ["dibangun", "didirikan", "perancangan"],
    "pemilik": ["kepemilikan", "milik", "pemrakarsa"],
    "lokasi": ["alamat", "letak", "terletak", "berada"],
    "dimana": ["lokasi", "alamat", "letak", "terletak", "berada"],
    "mana": ["lokasi", "alamat", "letak", "terletak"],
    "letak": ["lokasi", "alamat", "terletak", "berada"],
    "alamat": ["lokasi", "letak", "terletak"],
    "fungsi": ["digunakan", "penggunaan", "berfungsi", "alih fungsi"],
    "digunakan": ["fungsi", "penggunaan", "berfungsi"],
    "renovasi": ["pemugaran", "direnovasi", "dipugar", "revitalisasi"],
    "direnovasi": ["renovasi", "pemugaran", "dipugar"],
    "dipugar": ["pemugaran", "renovasi", "direnovasi"],
    "ukuran": ["luas", "dimensi", "meter"],
    "besar": ["luas", "ukuran", "dimensi"],
    "sejarah": ["riwayat", "kronologi", "latar belakang"],
    "tahun": ["tanggal", "kronologi", "pembangunan"],
}

FOLLOW_UP_MARKERS = {
    "semuanya", "ketiganya", "seluruhnya", "semua itu",
    "bangunannya", "gedungnya", "bangunan tersebut", "gedung tersebut",
    "bangunan ini", "gedung ini", "arsitekturnya", "arsiteknya", "fungsinya",
    "lokasinya", "letaknya", "sejarahnya", "pemiliknya", "ukurannya",
    "luasnya", "pembangunannya", "direnovasi", "dipugar",
}


def tokenize(text):
    """Tokenisasi sederhana yang ramah terhadap teks Bahasa Indonesia."""
    words = re.findall(r"[a-z0-9]+", str(text or "").lower())
    return [word for word in words if len(word) > 1 and word not in STOP_WORDS]


def build_contextual_query(question, previous_messages=None):
    """Tambahkan pertanyaan pengguna sebelumnya untuk follow-up singkat."""
    current = str(question or "").strip()
    normalized = re.sub(r"\s+", " ", current.lower()).strip()

    # Jangan otomatis menggabungkan semua pertanyaan pendek.
    # Contoh "Villa Isola" adalah penyebutan bangunan baru,
    # bukan selalu pertanyaan lanjutan dari topik sebelumnya.
    is_follow_up = (
        normalized in {"semua", "semuanya", "ketiganya", "seluruhnya"}
        or any(marker in normalized for marker in FOLLOW_UP_MARKERS)
    )

    if not is_follow_up or not previous_messages:
        return current

    previous_user_question = ""
    for message in reversed(previous_messages):
        if message.get("role") == "user":
            previous_user_question = str(message.get("content", "")).strip()
            if previous_user_question:
                break

    if previous_user_question:
        return f"{previous_user_question} {current}".strip()

    return current



# ==================================================
# CHUNKING BERDASARKAN STRUKTUR INFORMASI
# ==================================================


def _split_long_unit_by_words(text, max_chars):
    """
    Pecah satu butir informasi yang terlalu panjang
    berdasarkan batas kata.

    Penanda bullet tetap dipertahankan.
    """

    text = re.sub(
        r"\s+",
        " ",
        str(text or "")
    ).strip()

    if not text:
        return []

    if len(text) <= max_chars:
        return [text]

    # Mengenali penanda bullet atau daftar.
    marker_match = re.match(
        r"^\s*(?:[•●▪◦]|[-–—]|o\s+|\d+[.)])\s*",
        text
    )

    marker = (
        marker_match.group(0).strip()
        if marker_match else ""
    )

    body = (
        text[marker_match.end():].strip()
        if marker_match else text
    )

    pieces = []
    current_words = []

    first_prefix = (
        marker + " "
        if marker else ""
    )

    continuation_prefix = (
        marker + " (lanjutan) "
        if marker else "(lanjutan) "
    )

    for word in body.split():

        prefix = (
            first_prefix
            if not pieces
            else continuation_prefix
        )

        proposed = " ".join(
            current_words + [word]
        )

        if (
            current_words
            and len(prefix) + len(proposed) > max_chars
        ):

            pieces.append(
                prefix + " ".join(current_words)
            )

            current_words = [word]

        else:

            current_words.append(word)

    if current_words:

        prefix = (
            first_prefix
            if not pieces
            else continuation_prefix
        )

        pieces.append(
            prefix + " ".join(current_words)
        )

    return pieces


# ==================================================
# MENGENALI JUDUL DAN BUTIR INFORMASI
# ==================================================


def _extract_structured_units(text):
    """
    Mengubah teks menjadi unit informasi berdasarkan:

    - Bagian A: Informasi Identitas Bangunan
    - Bagian B: Sejarah dan Latar Belakang
    - Bagian C: Perkembangan dan Perubahan Fungsi
    - Bagian D: Peristiwa Sejarah dan Tokoh Penting
    - Bagian E: Arsitektur dan Nilai Budaya

    Setiap bullet dipertahankan sebagai satu unit.
    Baris lanjutan digabung dengan bullet sebelumnya.
    """

    text = str(text or "")

    text = text.replace(
        "\r\n", "\n"
    ).replace(
        "\r", "\n"
    )

    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Menggabungkan judul yang terpisah
    # menjadi dua baris akibat ekstraksi PDF.

    text = re.sub(
        r"(?im)^[ \t]*([A-E])\.[ \t]*\n"
        r"[ \t]*(?=(?:Informasi|Sejarah|Perkembangan|Peristiwa|Arsitektur)\b)",
        r"\1. ",
        text
    )

    # Mengenali judul bagian A-E meskipun
    # beberapa judul berada dalam satu baris.

    text = re.sub(
        r"[ \t]+(?=[A-E]\.\s+"
        r"(?:Informasi|Sejarah|Perkembangan|Peristiwa|Arsitektur)\b)",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    # Memisahkan bullet yang sebelumnya
    # menyatu dalam satu baris.

    text = re.sub(
        r"[ \t]+(?=[•●▪◦])",
        "\n",
        text
    )

    # Memisahkan daftar kronologi yang menyatu.
    # Contoh: 1. 1934: Grand Hotel Isola.

    text = re.sub(
        r"[ \t]+(?=\d+[.)]\s+(?:19|20)\d{2}\s*[:.)])",
        "\n",
        text
    )

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Mengenali judul bagian A-E.

    section_heading_pattern = re.compile(
        r"^\s*[A-E]\.\s+"
        r"(?:Informasi|Sejarah|Perkembangan|Peristiwa|Arsitektur)"
        r"\b.*$",
        re.IGNORECASE
    )

    # Mengenali awal suatu butir informasi.

    bullet_start_pattern = re.compile(
        r"^\s*(?:[•●▪◦]|\+|[-–—]\s+|o\s+|\d+[.)]\s+)"
    )

    units = []
    preamble = []

    current_section = ""
    current_item = ""

    def flush_item():

        nonlocal current_item

        if current_item:

            if current_section:

                units.append(
                    (current_section, current_item.strip())
                )

            else:

                preamble.append(
                    current_item.strip()
                )

        current_item = ""

    for line in lines:

        # Jika menemukan judul A-E,
        # mulai bagian informasi baru.

        if section_heading_pattern.match(line):

            flush_item()

            current_section = line

        # Jika menemukan bullet baru,
        # simpan bullet sebelumnya.

        elif bullet_start_pattern.match(line):

            flush_item()

            current_item = line

        # Baris biasa dianggap sebagai
        # kelanjutan dari informasi sebelumnya.

        else:

            if current_item:

                current_item += " " + line

            else:

                current_item = line

    flush_item()

    # Jika terdapat judul dokumen sebelum bagian A,
    # sertakan informasi tersebut pada bagian pertama.

    if preamble:

        if units:

            first_section = units[0][0]

            units.insert(
                0,
                (first_section, " ".join(preamble))
            )

        else:

            units.extend(
                ("", item)
                for item in preamble
            )

    return units


# ==================================================
# MEMECAH TEKS MENJADI CHUNK
# ==================================================


def split_text_into_chunks(
    text,
    max_chars=950,
    overlap_chars=120
):
    """
    Membuat chunk berdasarkan struktur bagian dan bullet.

    Strategi:
    1. Mengenali bagian A-E.
    2. Memisahkan bullet yang menyatu.
    3. Menggabungkan baris lanjutan dengan bullet sebelumnya.
    4. Mengelompokkan beberapa bullet selama belum
    melewati batas maksimum karakter.
    5. Mengulang judul bagian pada setiap chunk.
    6. Memecah bullet yang terlalu panjang pada batas kata.
    7. Menghindari overlap berlebihan.
    """

    units = _extract_structured_units(text)

    if not units:
        return []

    chunks = []

    current_section = None
    current_items = []

    def render_chunk(section, items):

        parts = []

        if section:
            parts.append(section)

        parts.extend(items)

        return "\n".join(parts).strip()

    def flush_chunk():

        nonlocal current_items

        if current_items:

            chunk = render_chunk(
                current_section or "",
                current_items
            )

            if chunk:
                chunks.append(chunk)

        current_items = []

    for section, item in units:

        # Jangan mencampurkan bagian A dengan B,
        # atau bagian B dengan C.

        if section != current_section:

            flush_chunk()

            current_section = section
            current_items = []

        # Ruang karakter tersedia untuk isi chunk
        # setelah judul bagian dimasukkan.

        available_chars = (
            max_chars - len(current_section) - 1
            if current_section
            else max_chars
        )

        available_chars = max(
            1,
            available_chars
        )

        # Memecah bullet jika terlalu panjang.

        item_parts = _split_long_unit_by_words(
            item,
            available_chars
        )

        for part in item_parts:

            candidate = render_chunk(
                current_section or "",
                current_items + [part]
            )

            if (
                not current_items
                or len(candidate) <= max_chars
            ):

                current_items.append(part)

                continue

            # Jika chunk sudah penuh,
            # simpan chunk sebelumnya.

            previous_item = current_items[-1]

            flush_chunk()

            # Overlap hanya menggunakan satu
            # butir lengkap yang pendek.

            if (
                overlap_chars > 0
                and len(previous_item) <= overlap_chars
            ):

                current_items = [previous_item]

            else:

                current_items = []

            candidate_with_overlap = render_chunk(
                current_section or "",
                current_items + [part]
            )

            if len(candidate_with_overlap) > max_chars:

                current_items = []

            current_items.append(part)

    flush_chunk()

    # Menghapus chunk kosong dan duplikat identik.

    unique_chunks = []
    seen = set()

    for chunk in chunks:

        key = re.sub(
            r"\s+",
            " ",
            chunk
        ).strip().lower()

        if key and key not in seen:

            seen.add(key)

            unique_chunks.append(
                chunk.strip()
            )

    return unique_chunks



def expand_query_tokens(question, building_name=""):
    """Ekspansi istilah query agar variasi kata tetap dapat ditemukan."""
    base_tokens = tokenize(f"{question} {building_name}")
    expanded = list(base_tokens)

    for token in base_tokens:
        for synonym in QUERY_SYNONYMS.get(token, []):
            expanded.extend(tokenize(synonym))

    # Buang duplikat sambil mempertahankan urutan.
    return list(dict.fromkeys(expanded))


def bm25_scores(query_tokens, documents_tokens, k1=1.5, b=0.75):
    """Hitung skor BM25 untuk setiap potongan dokumen."""
    document_count = len(documents_tokens)
    if document_count == 0:
        return []

    document_lengths = [len(tokens) for tokens in documents_tokens]
    average_length = sum(document_lengths) / max(document_count, 1)
    if average_length == 0:
        return [0.0] * document_count

    document_frequency = Counter()
    for tokens in documents_tokens:
        document_frequency.update(set(tokens))

    scores = []
    unique_query_tokens = list(dict.fromkeys(query_tokens))

    for tokens, doc_length in zip(documents_tokens, document_lengths):
        frequencies = Counter(tokens)
        score = 0.0

        for term in unique_query_tokens:
            term_frequency = frequencies.get(term, 0)
            if term_frequency == 0:
                continue

            df = document_frequency.get(term, 0)
            inverse_document_frequency = math.log(
                1 + (document_count - df + 0.5) / (df + 0.5)
            )

            denominator = term_frequency + k1 * (
                1 - b + b * doc_length / average_length
            )
            score += inverse_document_frequency * (
                term_frequency * (k1 + 1) / denominator
            )

        scores.append(score)

    return scores


def retrieve_relevant_sources(
    question,
    local_documents,
    selected_buildings,
    previous_messages=None,
    top_k_per_building=5,
    max_chunks_per_source=2,
):
    """Ambil potongan sumber lokal paling relevan per bangunan.

    Return:
        {
            "sources": list sumber dengan content yang sudah dipersempit,
            "query": query yang dipakai,
            "total_chunks": jumlah chunk kandidat,
            "selected_chunks": jumlah chunk terpilih,
            "details": ringkasan skor retrieval untuk debugging.
        }
    """
    contextual_query = build_contextual_query(question, previous_messages)

    source_by_id = {source.get("id"): source for source in local_documents}
    selected_sources = []
    details = []
    total_chunks = 0
    selected_chunk_count = 0

    for building_key in selected_buildings:
        building_info = BUILDING_INFO.get(building_key)
        if not building_info:
            continue

        prefix = building_info["prefix"]
        building_name = building_info["name"]
        building_sources = [
            source for source in local_documents
            if str(source.get("id", "")).startswith(prefix)
        ]

        candidate_chunks = []
        for source in building_sources:
            chunks = split_text_into_chunks(source.get("content", ""))
            for chunk_index, chunk_text in enumerate(chunks, start=1):
                searchable_text = " ".join([
                    str(source.get("title", "")),
                    str(source.get("publisher", "")),
                    chunk_text,
                ])
                candidate_chunks.append({
                    "source_id": source["id"],
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                    "searchable_text": searchable_text,
                })

        total_chunks += len(candidate_chunks)
        if not candidate_chunks:
            continue

        # Bangunan sudah dipisahkan berdasarkan prefix ID (GM/VI/DM),
        # jadi nama bangunan tidak perlu ikut menjadi kata pencarian.
        # Ini mencegah semua chunk mendapat skor hanya karena menyebut
        # nama bangunan yang sama.
        building_name_tokens = set(tokenize(building_name))
        query_tokens = [
            token
            for token in expand_query_tokens(contextual_query)
            if token not in building_name_tokens
        ]

        document_tokens = [
            tokenize(chunk["searchable_text"])
            for chunk in candidate_chunks
        ]
        scores = bm25_scores(query_tokens, document_tokens)

        ranked = sorted(
            zip(candidate_chunks, scores),
            key=lambda item: item[1],
            reverse=True,
        )

        # Abaikan hasil dengan skor terlalu rendah dibandingkan
        # hasil terbaik untuk bangunan yang sedang diproses.
        best_score = ranked[0][1] if ranked else 0.0
        minimum_score = max(0.15, best_score * 0.30)

        chunks_per_source = defaultdict(int)
        selected_by_source = defaultdict(list)
        selected_order = []

        for chunk, score in ranked:
            if score < minimum_score:
                continue

            source_id = chunk["source_id"]
            if chunks_per_source[source_id] >= max_chunks_per_source:
                continue

            if source_id not in selected_by_source:
                selected_order.append(source_id)

            selected_by_source[source_id].append((chunk, score))
            chunks_per_source[source_id] += 1
            selected_chunk_count += 1

            if sum(len(items) for items in selected_by_source.values()) >= top_k_per_building:
                break

        for source_id in selected_order:
            original_source = source_by_id[source_id]
            chosen_chunks = selected_by_source[source_id]

            retrieved_source = original_source.copy()
            
            retrieved_source["content"] = "\n\n".join(
                item[0]["text"] for item in chosen_chunks
            )

            retrieved_source["retrieval_score"] = round(
                max(item[1] for item in chosen_chunks), 4
            )
            retrieved_source["retrieved_chunk_count"] = len(chosen_chunks)
            selected_sources.append(retrieved_source)

            details.append({
                "building": building_name,
                "source_id": source_id,
                "score": retrieved_source["retrieval_score"],
                "chunks": len(chosen_chunks),
                # Teks potongan yang benar-benar dipilih BM25.
                # Data ini digunakan untuk preview/debugging di Streamlit.
                "previews": [
                    {
                        "chunk_index": item[0]["chunk_index"],
                        "score": round(item[1], 4),
                        "text": item[0]["text"],
                    }
                    for item in chosen_chunks
                ],
            })

    return {
        "sources": selected_sources,
        "query": contextual_query,
        "total_chunks": total_chunks,
        "selected_chunks": selected_chunk_count,
        "details": details,
    }
