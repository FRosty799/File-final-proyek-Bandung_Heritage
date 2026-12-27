
"""
Function Calling tools untuk Bandung Heritage.

Fungsi ini mengambil fakta bangunan secara terstruktur
dan mengembalikan ID sumber yang mendukung setiap fakta.
"""

import re


# ==================================================
# 1. DATA FAKTA BANGUNAN
# ==================================================

BUILDING_DATA = {

    # ----------------------------------------------
    # GEDUNG MERDEKA
    # ----------------------------------------------

    "gedung_merdeka": {
        "name": "Gedung Merdeka",

        "aliases": [
            "gedung merdeka",
            "societeit concordia",
            "sociëteit concordia",
            "museum kaa"
        ],

        "facts": {

            "address": [
                {
                    "value": "Jalan Asia Afrika No. 65, Bandung.",
                    "sources": ["GM1", "GM2", "GM4"]
                }
            ],

            "construction_year": [
                {
                    "value": "1895.",
                    "sources": ["GM1", "GM2", "GM3", "GM4"]
                }
            ],

            "architect": [
                {
                    "value": (
                        "Van Galen Last melakukan renovasi "
                        "pada tahun 1920."
                    ),
                    "sources": ["GM1", "GM4"]
                },
                {
                    "value": (
                        "C.P. Wolff Schoemaker melakukan "
                        "renovasi pada tahun 1927–1929."
                    ),
                    "sources": ["GM1", "GM4"]
                },
                {
                    "value": (
                        "A.F. Aalbers melakukan renovasi "
                        "pada tahun 1937–1940."
                    ),
                    "sources": ["GM1", "GM4"]
                }
            ],

            "architecture_style": [
                {
                    "value": (
                        "Indis Empire Style, terkait renovasi "
                        "Van Galen Last pada tahun 1920."
                    ),
                    "sources": ["GM4"]
                },
                {
                    "value": (
                        "Art Deco Geometrik, terkait renovasi "
                        "C.P. Wolff Schoemaker pada 1927–1929."
                    ),
                    "sources": ["GM4"]
                },
                {
                    "value": (
                        "International Style / Nieuw Bouwen, "
                        "terkait renovasi A.F. Aalbers pada "
                        "1937–1940."
                    ),
                    "sources": ["GM4"]
                },
                {
                    "value": "Art Deco.",
                    "sources": ["GM1", "GM2"]
                }
            ],

            "original_function": [
                {
                    "value": (
                        "Tempat pertemuan, sosialisasi, rekreasi, "
                        "pesta dansa, pertunjukan musik dan tari, "
                        "serta olahraga bagi anggota Societeit Concordia."
                    ),
                    "sources": ["GM1", "GM2", "GM4"]
                }
            ],

            "current_function": [
                {
                    "value": (
                        "Museum Konferensi Asia Afrika dan "
                        "objek wisata sejarah serta budaya."
                    ),
                    "sources": ["GM1", "GM2", "GM3"]
                }
            ]
        },
        
        "notes": {
            "architect": (
                "Arsitek yang merancang bangunan pertama "
                "Societeit Concordia pada tahun 1895 belum "
                "teridentifikasi secara spesifik dalam sumber "
                "yang tersedia. Jangan menyebut Van Galen Last, "
                "C.P. Wolff Schoemaker, atau A.F. Aalbers sebagai "
                "perancang bangunan pertama tersebut. "

                "Untuk renovasi dan perubahan bangunan, GM4 "
                "mencatat Van Galen Last pada tahun 1920, "
                "C.P. Wolff Schoemaker pada tahun 1927–1929, "
                "dan A.F. Aalbers pada tahun 1937–1940. "

                "Namun, GM2 merangkum renovasi total pada "
                "tahun 1926 dengan menyebut Schoemaker, "
                "Aalbers, dan Van Gallen. Terdapat perbedaan "
                "kronologi dan atribusi antara sumber GM2 "
                "dan GM4. Jangan menggabungkan kedua catatan "
                "tersebut menjadi satu kronologi yang pasti. "
                "Apabila menjelaskan kronologi renovasi, "
                "atribusi setiap informasi harus disertai "
                "sumbernya."
            )
        }
    },


    # ----------------------------------------------
    # VILLA ISOLA
    # ----------------------------------------------

    "villa_isola": {
        "name": "Villa Isola",

        "aliases": [
            "villa isola",
            "bumi siliwangi",
            "gedung isola"
        ],

        "facts": {

            "address": [
                {
                    "value": (
                        "Jalan Setiabudi No. 229, Kelurahan Isola, "
                        "Kecamatan Sukasari, Kota Bandung, Jawa Barat."
                    ),
                    "sources": ["VI1"]
                }
            ],

            "construction_year": [
                {
                    "value": (
                        "Dibangun pada tahun 1933. "
                        "Perencanaan dimulai pada tahun 1932."
                    ),
                    "sources": ["VI1", "VI2", "VI3"]
                }
            ],

            "architect": [
                {
                    "value": (
                        "Prof. Charles Prosper Wolff Schoemaker "
                        "(C.P. Wolff Schoemaker)."
                    ),
                    "sources": ["VI1", "VI2", "VI3"]
                },
                {
                    "label": "Biro arsitektur",
                    "value": (
                        "Pengerjaan perancangan dan pembangunan "
                        "dilakukan melalui biro AIA "
                        "(Algemeen Ingenieurs en Architecten)."
                    ),
                    "sources": ["VI1"]
                }
            ],
            
            

            "architecture_style": [
                {
                    "value": "Art Deco Streamline.",
                    "sources": ["VI1"]
                },
                {
                    "value": (
                        "Art Deco atau arsitektur modern "
                        "dengan konsep tradisional."
                    ),
                    "sources": ["VI2"]
                },
                {
                    "value": "Art Deco.",
                    "sources": ["VI3"]
                }
            ],

            "original_function": [
                {
                    "value": (
                        "Rumah tinggal pribadi yang megah "
                        "milik Dominique Willem Berretty."
                    ),
                    "sources": ["VI1", "VI2", "VI3"]
                }
            ],

            "current_function": [
                {
                    "value": (
                        "Kantor Sekretariat atau Rektorat "
                        "Universitas Pendidikan Indonesia (UPI)."
                    ),
                    "sources": ["VI1", "VI2", "VI3"]
                }
            ]
        },
        "notes": {
            "construction_year": (
                "Terdapat perbedaan pencatatan kronologi "
                "pembangunan Villa Isola. "

                "VI1 mencatat rencana pembangunan dimulai "
                "Oktober 1932, peletakan batu pertama pada "
                "Maret 1933, dan bangunan selesai pada "
                "Desember 1933. "

                "VI3 mencatat rancangan dibuat pada tahun "
                "1932, pembangunan dimulai Oktober 1932, "
                "peletakan batu pertama pada 12 Maret 1933, "
                "bangunan selesai pada Maret 1933, dan "
                "diresmikan pada 17 Desember 1933. "

                "W1 juga mencatat pembangunan dimulai "
                "Oktober 1932 dan selesai sekitar Maret 1933. "

                "PENTING: Jangan menyebut VI3 mencatat "
                "penyelesaian bangunan pada Desember 1933. "
                "Dalam VI3, tanggal 17 Desember 1933 adalah "
                "tanggal peresmian. "

                "Terdapat perbedaan antara VI1 dan VI3 "
                "mengenai tanggal penyelesaian bangunan. "
                "Sumber yang tersedia belum menjelaskan "
                "penyebab perbedaan tersebut. Jangan "
                "mengarang penjelasan atau menyimpulkan "
                "penyebabnya tanpa bukti."
            )
        }
    },


    # ----------------------------------------------
    # DE MAJESTIC
    # ----------------------------------------------

    "de_majestic": {
        "name": "De Majestic",

        "aliases": [
            "de majestic",
            "concordia bioscoop",
            "majestic bioscoop",
            "new majestic"
        ],

        "facts": {

            "address": [
                {
                    "value": (
                        "Jalan Braga No. 1, Kelurahan Braga, "
                        "Kecamatan Sumur Bandung, Kota Bandung, "
                        "Jawa Barat 40111."
                    ),
                    "sources": ["DM2"]
                }
            ],

            "construction_year": [
                {
                    "value": (
                        "Tahun 1922 menurut jurnal Itenas."
                    ),
                    "sources": ["DM1"]
                },
                {
                    "value": (
                        "Tahun 1922, dengan variasi catatan "
                        "1920/1922 pada bagian deskripsi."
                    ),
                    "sources": ["DM2"]
                },
                {
                    "value": (
                        "Mulai dibangun pada tahun 1925."
                    ),
                    "sources": ["DM3"]
                },
                {
                    "value": (
                        "Tahun pembuatan atau pembangunan "
                        "dicatat sebagai 1922."
                    ),
                    "sources": ["DM4"]
                }
            ],

            "architect": [
                {
                    "value": "C.P. Wolff Schoemaker.",
                    "sources": ["DM1", "DM2", "DM3", "DM4"]
                }
            ],

            "architecture_style": [
                {
                    "value": (
                        "Indische Architektuur atau "
                        "Kolonial Tropis."
                    ),
                    "sources": ["DM1"]
                },
                {
                    "value": (
                        "Perpaduan Art Deco dan Kolonial Neo-Klasik "
                        "(Art Deco Ornamental / Deco Decorative)."
                    ),
                    "sources": ["DM2"]
                },
                {
                    "value": "Gaya Kolonial.",
                    "sources": ["DM3"]
                },
                {
                    "value": "Art Deco.",
                    "sources": ["DM4"]
                }
            ],

            "original_function": [
                {
                    "value": (
                        "Gedung bioskop bernama Concordia Bioscoop "
                        "yang dibangun sebagai tempat hiburan "
                        "masyarakat kalangan atas."
                    ),
                    "sources": ["DM1", "DM2", "DM3"]
                }
            ],

            "current_function": [
                {
                    "value": (
                        "Gedung serbaguna untuk kegiatan seni, "
                        "pertunjukan, pameran, dan pertemuan."
                    ),
                    "sources": ["DM1", "DM2"]
                },
                {
                    "value": (
                        "Pusat Seni dan Budaya Jawa Barat, "
                        "sebagaimana dicatat dalam sumber pemerintah "
                        "tahun 2019."
                    ),
                    "sources": ["DM3"]
                }
            ]
        }
    }
}


# ==================================================
# 2. LABEL INFORMASI
# ==================================================

INFORMATION_LABELS = {
    "address": "Alamat atau lokasi",
    "construction_year": "Tahun pembangunan",
    "architect": "Arsitek atau perancang",
    "architecture_style": "Gaya arsitektur",
    "original_function": "Fungsi asli",
    "current_function": "Fungsi saat ini"
}


# ==================================================
# 3. NORMALISASI NAMA
# ==================================================

def normalize_text(text):

    text = str(text or "").lower()

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text
    )

    return " ".join(text.split())


# ==================================================
# 4. MENCARI BANGUNAN
# ==================================================

def find_building(building_name):

    requested_name = normalize_text(building_name)

    for key, building in BUILDING_DATA.items():

        possible_names = [
            building["name"],
            key.replace("_", " ")
        ] + building["aliases"]

        for alias in possible_names:

            if requested_name == normalize_text(alias):

                return key, building

    return None, None


# ==================================================
# 5. FUNGSI UTAMA FUNCTION CALLING
# ==================================================


def get_building_information(
    building_name,
    information_type
):
    """
    Mengambil informasi bangunan berdasarkan nama
    dan jenis informasi yang diminta.

    Args:
        building_name:
            Nama bangunan, misalnya Villa Isola.

        information_type:
            address, construction_year, architect,
            architecture_style, original_function,
            current_function, atau all.

    Returns:
        Dictionary berisi fakta, ID sumber,
        dan catatan keterbatasan informasi jika tersedia.
    """

    # 1. Mencari bangunan.
    building_key, building = find_building(
        building_name
    )

    if not building:

        return {
            "status": "not_found",
            "message": (
                "Bangunan tidak ditemukan dalam "
                "database Bandung Heritage."
            )
        }

    # 2. Menormalisasi jenis informasi.
    information_type = normalize_text(
        information_type
    ).replace(" ", "_")
    
    # 3. Memilih informasi yang diminta.
    if information_type == "all":

        selected_facts = building["facts"]

    elif information_type in INFORMATION_LABELS:

        # Jenis informasi dikenal oleh sistem,
        # tetapi belum tentu tersedia untuk bangunan.
        if information_type not in building["facts"]:

            return {
                "status": "not_available",
                "building": building["name"],
                "requested_information": information_type,
                "message": (
                    "Jenis informasi ini dikenal oleh "
                    "Bandung Heritage, tetapi datanya "
                    "belum tersedia untuk bangunan "
                    + building["name"] + "."
                ),
                "available_information": list(
                    building["facts"].keys()
                )
            }

        selected_facts = {
            information_type: building["facts"][information_type]
        }

    else:

        return {
            "status": "invalid_information_type",
            "building": building["name"],
            "message": (
                "Jenis informasi tidak dikenal "
                "oleh sistem Bandung Heritage."
            ),
            "available_information": list(
                INFORMATION_LABELS.keys()
            )
        }


    # 4. Menyusun fakta dan sumber.
    facts = []

    for field, records in selected_facts.items():

        for record in records:

            facts.append({
                "information_type": field,
                "label": record.get(
                    "label",
                    INFORMATION_LABELS[field]
                ),
                "value": record["value"],
                "sources": record["sources"]
            })

    # 5. Memeriksa ketersediaan fakta.
    if not facts:

        return {
            "status": "not_available",
            "building": building["name"],
            "message": (
                "Informasi yang diminta belum tersedia "
                "dalam database Bandung Heritage."
            )
        }

    # 6. Membuat hasil utama.
    result = {
        "status": "success",
        "building": building["name"],
        "requested_information": information_type,
        "facts": facts
    }

    # 7. Mengambil catatan keterbatasan informasi.
    building_notes = building.get("notes", {})

    if information_type == "all":

        selected_notes = building_notes

    else:

        selected_notes = {}

        if information_type in building_notes:

            selected_notes[information_type] = (
                building_notes[information_type]
            )

    # 8. Menambahkan notes jika tersedia.
    if selected_notes:

        result["notes"] = selected_notes

    # 9. Mengembalikan hasil.
    return result



# ==================================================
# 6. DEFINISI TOOL UNTUK GEMINI INTERACTIONS API
# ==================================================

BUILDING_TOOL = {
    "type": "function",

    "name": "get_building_information",

    "description": (
        "Mengambil informasi terstruktur mengenai bangunan "
        "bersejarah yang termasuk dalam cakupan Bandung Heritage. "
        "Gunakan fungsi ini ketika pengguna meminta fakta spesifik "
        "seperti alamat, tahun pembangunan, arsitek, gaya arsitektur, "
        "fungsi asli, atau fungsi saat ini. "
        "Jika meminta seluruh informasi, gunakan information_type all. "
        "Jangan menggunakan fungsi ini untuk bangunan di luar cakupan."
    ),

    "parameters": {
        "type": "object",

        "properties": {

            "building_name": {
                "type": "string",

                "enum": [
                    "Gedung Merdeka",
                    "Villa Isola",
                    "De Majestic"
                ],

                "description": (
                    "Nama bangunan yang ingin dicari informasinya."
                )
            },

            "information_type": {
                "type": "string",

                "enum": [
                    "address",
                    "construction_year",
                    "architect",
                    "architecture_style",
                    "original_function",
                    "current_function",
                    "all"
                ],

                "description": (
                    "Jenis informasi yang ingin diambil."
                )
            }
        },

        "required": [
            "building_name",
            "information_type"
        ]
    }
}


# ==================================================
# 7. PENGUJIAN MANDIRI
# ==================================================

if __name__ == "__main__":

    print("TEST 1: ARSITEK VILLA ISOLA")

    result = get_building_information(
        "Villa Isola",
        "architect"
    )

    print(result)

    print("\nTEST 2: TAHUN PEMBANGUNAN DE MAJESTIC")

    result = get_building_information(
        "De Majestic",
        "construction_year"
    )

    print(result)

    print("\nTEST 3: ALAMAT GEDUNG MERDEKA")

    result = get_building_information(
        "Gedung Merdeka",
        "address"
    )

    print(result)
    
    print("\nTEST 4: FUNGSI SAAT INI DE MAJESTIC")

    result = get_building_information(
        "De Majestic",
        "current_function"
    )

    print(result)
    
    print("\nTEST 5: CATATAN ARSITEK GEDUNG MERDEKA")

    result = get_building_information(
        "Gedung Merdeka",
        "architect"
    )

    print(result)
    
    print("\nTEST 6: INFORMASI VALID TETAPI TIDAK TERSEDIA")

    # Simpan dan keluarkan data sementara untuk simulasi.
    temporary_fact = BUILDING_DATA["de_majestic"]["facts"].pop(
        "current_function",
        None
    )

    try:

        result = get_building_information(
            "De Majestic",
            "current_function"
        )

        print(result)

    finally:

        # Mengembalikan data setelah pengujian.
        if temporary_fact is not None:

            BUILDING_DATA["de_majestic"]["facts"][
                "current_function"
            ] = temporary_fact
            
    print("\nTEST 7: JENIS INFORMASI TIDAK DIKENAL")

    result = get_building_information(
        "De Majestic",
        "unknown_information"
    )

    print(result)
    

    print("\nTEST 8: AUDIT STRUKTUR DATA")

    expected_prefixes = {
            "gedung_merdeka": "GM",
            "villa_isola": "VI",
            "de_majestic": "DM"
        }

    audit_errors = []

    for building_key, building in BUILDING_DATA.items():

        prefix = expected_prefixes.get(building_key)

        if prefix is None:
            audit_errors.append(
                f"Nama key bangunan tidak dikenal: {building_key}"
            )
            continue

        facts = building.get("facts")

        if not isinstance(facts, dict):
            audit_errors.append(
                f"{building_key}: facts bukan dictionary."
            )
            continue

        for information_type, records in facts.items():

            if information_type not in INFORMATION_LABELS:
                audit_errors.append(
                    f"{building_key}: jenis informasi "
                    f"tidak dikenal: {information_type}"
                )
                continue

            if not isinstance(records, list) or not records:
                audit_errors.append(
                    f"{building_key}: data {information_type} "
                    f"kosong atau bukan list."
                )
                continue

            for index, record in enumerate(records, start=1):

                if not isinstance(record, dict):
                    audit_errors.append(
                        f"{building_key}: record "
                        f"{information_type} ke-{index} "
                        f"bukan dictionary."
                    )
                    continue

                value = record.get("value")

                if not isinstance(value, str) or not value.strip():
                    audit_errors.append(
                        f"{building_key}: value kosong pada "
                        f"{information_type} ke-{index}."
                    )

                sources = record.get("sources")

                if not isinstance(sources, list) or not sources:
                    audit_errors.append(
                        f"{building_key}: sources kosong pada "
                        f"{information_type} ke-{index}."
                    )
                else:
                    for source_id in sources:

                        if (
                            not isinstance(source_id, str)
                            or not source_id.startswith(prefix)
                            or not source_id[len(prefix):].isdigit()
                        ):
                            audit_errors.append(
                                f"{building_key}: format source ID "
                                f"tidak sesuai: {source_id}"
                            )

                if "label" in record:
                    label = record["label"]

                    if not isinstance(label, str) or not label.strip():
                        audit_errors.append(
                            f"{building_key}: label kosong pada "
                            f"{information_type} ke-{index}."
                        )

        notes = building.get("notes", {})

        if not isinstance(notes, dict):
            audit_errors.append(
                f"{building_key}: notes bukan dictionary."
            )
        else:
            for note_type, note_value in notes.items():

                if note_type not in INFORMATION_LABELS:
                    audit_errors.append(
                        f"{building_key}: jenis catatan "
                        f"tidak dikenal: {note_type}"
                    )

                if not isinstance(note_value, str) or not note_value.strip():
                    audit_errors.append(
                        f"{building_key}: catatan {note_type} kosong."
                    )


    if audit_errors:
        print("HASIL AUDIT: DITEMUKAN MASALAH")

        for error in audit_errors:
            print("-", error)

    else:
        print("HASIL AUDIT: BERHASIL")
        print("Seluruh struktur data memenuhi pemeriksaan.")
        
    print("\nTEST 9: AUDIT SOURCE ID TERHADAP SOURCE CATALOG")

    from source_manager import SOURCE_CATALOG, load_building_sources

    catalog_ids = {}
    loaded_ids = {}

    audit_errors = []

    # 1. Memeriksa katalog dan memuat seluruh sumber.
    for building_key, source_records in SOURCE_CATALOG.items():

        catalog_ids[building_key] = set()

        for source in source_records:

            source_id = source.get("id")

            if not isinstance(source_id, str) or not source_id.strip():
                audit_errors.append(
                    f"{building_key}: ditemukan Source ID kosong."
                )
                continue

            if source_id in catalog_ids[building_key]:
                audit_errors.append(
                    f"{building_key}: Source ID duplikat: {source_id}"
                )
            else:
                catalog_ids[building_key].add(source_id)

        # Mencoba memuat sumber dari PDF dan katalog.
        try:
            loaded_sources = load_building_sources(building_key)

        except Exception as error:
            audit_errors.append(
                f"{building_key}: gagal memuat sumber: {error}"
            )
            loaded_ids[building_key] = set()
            continue

        loaded_ids[building_key] = set()

        for source in loaded_sources:

            source_id = source.get("id")
            content = source.get("content")

            if not isinstance(source_id, str) or not source_id.strip():
                audit_errors.append(
                    f"{building_key}: sumber yang dimuat "
                    "memiliki ID kosong."
                )
                continue

            loaded_ids[building_key].add(source_id)

            if not isinstance(content, str) or not content.strip():
                audit_errors.append(
                    f"{building_key}: konten sumber "
                    f"{source_id} kosong."
                )

        # Memastikan seluruh ID katalog berhasil dimuat.
        missing_ids = (
            catalog_ids[building_key] - loaded_ids[building_key]
        )

        for source_id in missing_ids:
            audit_errors.append(
                f"{building_key}: {source_id} terdaftar "
                "tetapi tidak berhasil dimuat."
            )

        # Memastikan tidak ada ID tambahan yang tidak terdaftar.
        unexpected_ids = (
            loaded_ids[building_key] - catalog_ids[building_key]
        )

        for source_id in unexpected_ids:
            audit_errors.append(
                f"{building_key}: {source_id} berhasil dimuat "
                "tetapi tidak terdaftar dalam katalog."
            )


    # 2. Memeriksa seluruh Source ID yang digunakan BUILDING_DATA.
    used_ids = {}

    for building_key, building in BUILDING_DATA.items():

        used_ids[building_key] = set()

        if building_key not in catalog_ids:
            audit_errors.append(
                f"{building_key}: tidak ditemukan dalam SOURCE_CATALOG."
            )
            continue

        for information_type, records in building.get("facts", {}).items():

            for index, record in enumerate(records, start=1):

                for source_id in record.get("sources", []):

                    used_ids[building_key].add(source_id)

                    if source_id not in catalog_ids[building_key]:
                        audit_errors.append(
                            f"{building_key}: Source ID {source_id} "
                            f"pada {information_type} ke-{index} "
                            "tidak terdaftar dalam katalog."
                        )

                    elif source_id not in loaded_ids.get(building_key, set()):
                        audit_errors.append(
                            f"{building_key}: Source ID {source_id} "
                            "terdaftar tetapi tidak berhasil dimuat."
                        )


    # 3. Menampilkan hasil audit.
    if audit_errors:

        print("HASIL AUDIT: DITEMUKAN MASALAH")

        for error in audit_errors:
            print("-", error)

    else:

        print("HASIL AUDIT: BERHASIL")
        print("Seluruh Source ID terdaftar dan berhasil dimuat.")

        for building_key in BUILDING_DATA:

            print(
                f"{BUILDING_DATA[building_key]['name']}: "
                f"{len(catalog_ids.get(building_key, set()))} "
                f"ID katalog, "
                f"{len(loaded_ids.get(building_key, set()))} "
                f"ID berhasil dimuat, "
                f"{len(used_ids.get(building_key, set()))} "
                f"ID digunakan BUILDING_DATA."
            )

    print("\nTEST 12: AUDIT CAKUPAN INFORMASI")

    for building_key, building in BUILDING_DATA.items():

        facts = building.get("facts", {})

        print(f"\nBangunan: {building['name']}")

        for information_type, label in INFORMATION_LABELS.items():

            records = facts.get(information_type, [])

            if records:
                print(f"[TERSEDIA] {information_type}")
            else:
                print(f"[BELUM TERSEDIA] {information_type}")

    print("\nTEST 13: FUNCTION CALLING - ALL INFORMATION")

    building_names = [
        "Gedung Merdeka",
        "Villa Isola",
        "De Majestic"
    ]

    for building_name in building_names:

        print(f"\nBangunan: {building_name}")

        result = get_building_information(
            building_name,
            "all"
        )

        print("Status:", result.get("status"))

        if result.get("status") == "success":

            facts = result.get("facts", [])

            print("Jumlah fakta:", len(facts))

            for fact in facts:
                print(
                    f"- {fact['label']}: {fact['value']}"
                )
                print(
                    f"  Sumber: {fact['sources']}"
                )

            notes = result.get("notes", {})

            if notes:
                print("Catatan tambahan:")

                for note_type, note_value in notes.items():
                    print(f"- {note_type}: {note_value}")

        else:
            print("Hasil:", result)
            
        print("\nPENGUJIAN CATATAN KRONOLOGI VILLA ISOLA")

        result = get_building_information(
            "Villa Isola",
            "construction_year"
        )

        print(result)