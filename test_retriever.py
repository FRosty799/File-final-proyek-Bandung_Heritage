"""Tes sederhana untuk memeriksa ranking retriever Bandung Heritage."""

from retriever import retrieve_relevant_sources, split_text_into_chunks


SAMPLE_SOURCES = [
    {
        "id": "VI1",
        "title": "Keputusan Wali Kota tentang Villa Isola",
        "publisher": "Pemerintah Kota Bandung",
        "year": "2026",
        "quality": "Dokumen resmi",
        "url": "https://example.com/vi1",
        "verification_note": "Catatan sumber resmi.",
        "content": (
            "Villa Isola dirancang oleh arsitek C.P. Wolff Schoemaker. "
            "Pemilik awal bangunan adalah Dominique Willem Berretty. "
            "Bangunan ini memiliki gaya Art Deco Streamline."
        ),
    },
    {
        "id": "VI2",
        "title": "Sejarah Villa Isola",
        "publisher": "Universitas Pendidikan Indonesia",
        "year": "Tidak dicantumkan",
        "quality": "Sumber akademik universitas",
        "url": "https://example.com/vi2",
        "verification_note": "",
        "content": (
            "Rencana pembangunan Villa Isola dimulai pada Oktober 1932. "
            "Peletakan batu pertama dilakukan pada Maret 1933. "
            "Pembangunan selesai pada Desember 1933."
        ),
    },
    {
        "id": "VI3",
        "title": "Lokasi Villa Isola",
        "publisher": "Pemerintah Kota Bandung",
        "year": "2024",
        "quality": "Publikasi pemerintah",
        "url": "https://example.com/vi3",
        "verification_note": "",
        "content": (
            "Villa Isola terletak di Jalan Setiabudi No. 229, "
            "Kelurahan Isola, Kecamatan Sukasari, Kota Bandung."
        ),
    },
]


def test_chunk_boundaries():
    """Pastikan chunk panjang dipotong pada batas kata dan ukurannya terjaga."""
    long_text = (
        "Villa Isola dirancang oleh arsitek C.P. Wolff Schoemaker. "
        "Concordia Bioscoop memiliki sejarah panjang di Kota Bandung. "
    ) * 18

    chunks = split_text_into_chunks(
        long_text,
        max_chars=180,
        overlap_chars=30,
    )

    assert len(chunks) > 1, "Teks panjang seharusnya terbagi menjadi beberapa chunk."

    for chunk in chunks:
        assert len(chunk) <= 180, "Chunk melebihi batas karakter."
        assert chunk.strip(), "Chunk tidak boleh kosong."
        assert not chunk.startswith("illa "), "Chunk terpotong di tengah kata Villa."
        assert not chunk.startswith("ordia "), "Chunk terpotong di tengah kata Concordia."

    print("Tes batas kata dan pemotongan chunk berhasil.")



def test_overlap_keeps_complete_line():
    """
    Memastikan overlap mempertahankan satu baris bullet
    secara utuh dan judul bagian tetap tersedia.
    """

    first_line = "A. Informasi Identitas Bangunan"
    second_line = "• Nama resmi bangunan: Villa Isola."
    third_line = "• Nama lain/lama: Grand Hotel Isola dan Bumi Siliwangi."
    fourth_line = "• Lokasi/alamat: Jalan Setiabudi No. 229, Kota Bandung."

    text = "\n".join([
        first_line,
        second_line,
        third_line,
        fourth_line
    ])

    # ==========================================
    # TES 1: OVERLAP DENGAN RUANG YANG CUKUP
    # ==========================================

    chunks = split_text_into_chunks(
        text,
        max_chars=150,
        overlap_chars=60
    )

    assert len(chunks) == 2, (
        f"Seharusnya menghasilkan 2 chunk, "
        f"tetapi menghasilkan {len(chunks)}."
    )

    # Judul bagian dan bullet terakhir dari chunk
    # sebelumnya harus dipertahankan sebagai overlap.

    expected_start = (
        first_line + "\n"
        + third_line + "\n"
        + fourth_line
    )

    assert chunks[1].startswith(expected_start), (
        "Overlap harus mempertahankan bullet lengkap "
        "dan judul bagian."
    )

    assert third_line in chunks[0]
    assert third_line in chunks[1]
    assert fourth_line in chunks[1]

    assert all(len(chunk) <= 150 for chunk in chunks), (
        "Panjang chunk tidak boleh melebihi 150 karakter."
    )

    # ==========================================
    # TES 2: OVERLAP KETIKA RUANG TERBATAS
    # ==========================================

    limited_chunks = split_text_into_chunks(
        text,
        max_chars=100,
        overlap_chars=40
    )

    # Semua informasi harus tetap tersedia.

    for line in [second_line, third_line, fourth_line]:

        assert any(
            line in chunk
            for chunk in limited_chunks
        ), f"Informasi hilang: {line}"

    # Setiap chunk harus mempertahankan judul bagian.

    for chunk in limited_chunks:

        assert chunk.startswith(first_line), (
            "Setiap chunk harus memiliki judul bagian."
        )

        assert len(chunk) <= 100, (
            "Chunk melebihi batas 100 karakter."
        )

    assert not any(
        chunk.startswith("Isola.")
        for chunk in limited_chunks
    ), "Chunk tidak boleh dimulai dengan fragmen kata."

    print("Tes overlap pada batas baris berhasil.")
    print("Tes chunking dengan batas karakter berhasil.")


def main():
    test_chunk_boundaries()
    test_overlap_keeps_complete_line()

    result = retrieve_relevant_sources(
        question="Siapa arsitek Villa Isola?",
        local_documents=SAMPLE_SOURCES,
        selected_buildings=["villa_isola"],
        top_k_per_building=5,
        max_chunks_per_source=2,
    )

    retrieved_ids = [source["id"] for source in result["sources"]]

    print("Query:", result["query"])
    print("Jumlah chunk kandidat:", result["total_chunks"])
    print("Jumlah chunk terpilih:", result["selected_chunks"])
    print("Sumber terpilih:", retrieved_ids)
    print("Detail:", result["details"])

    # Pastikan retrieval juga mengembalikan isi potongan untuk preview.
    assert result["details"], "Detail retrieval seharusnya tersedia."
    assert result["details"][0]["previews"], "Preview potongan seharusnya tersedia."
    assert result["details"][0]["previews"][0]["text"], "Teks preview tidak boleh kosong."

    assert "VI1" in retrieved_ids, "Sumber tentang arsitek seharusnya terambil."
    assert "VI3" not in retrieved_ids, "Sumber lokasi saja seharusnya tidak terpilih."

    follow_up = retrieve_relevant_sources(
        question="Bagaimana gaya arsitekturnya?",
        local_documents=SAMPLE_SOURCES,
        selected_buildings=["villa_isola"],
        previous_messages=[
            {"role": "user", "content": "Siapa arsitek Villa Isola?"}
        ],
    )

    print("Query follow-up:", follow_up["query"])
    print("Sumber follow-up:", [s["id"] for s in follow_up["sources"]])
    assert "VI1" in [s["id"] for s in follow_up["sources"]]

    print("\nTes retriever berhasil.")


if __name__ == "__main__":
    main()
