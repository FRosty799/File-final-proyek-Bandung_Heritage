
from source_manager import (
    SOURCE_CATALOG,
    load_building_sources
)


# Semua bangunan yang akan diuji
BUILDINGS = [
    "gedung_merdeka",
    "villa_isola",
    "de_majestic"
]


print("=" * 65)
print("PENGUJIAN PEMISAHAN REFERENSI BANDUNG HERITAGE")
print("=" * 65)


total_sources = 0


for building_key in BUILDINGS:

    print(f"\nBANGUNAN: {building_key.upper()}")
    print("-" * 65)

    try:

        sources = load_building_sources(building_key)

        for source in sources:

            total_sources += 1

            print(
                f"\nID       : {source['id']}"
            )

            print(
                f"Judul    : {source['title']}"
            )

            print(
                f"Penerbit : {source['publisher']}"
            )

            print(
                f"Tahun    : {source['year']}"
            )

            print(
                f"URL      : {source['url'] or 'Belum tersedia'}"
            )

            print(
                f"Karakter : {len(source['content'])}"
            )

            if len(source["content"]) > 100:

                print("Status   : BERHASIL")

            else:

                print("Status   : PERLU DIPERIKSA")

    except Exception as e:

        print("ERROR:", e)


print("\n" + "=" * 65)

print(
    f"TOTAL SUMBER BERHASIL DITEMUKAN: {total_sources}"
)

print("=" * 65)
