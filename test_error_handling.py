
from function_calling_utils import process_function_call


print("=" * 55)
print("PENGUJIAN ERROR HANDLING FUNCTION CALLING")
print("=" * 55)


# TEST 1: Argumen normal.
result, arguments, error = process_function_call(
    "get_building_information",
    {
        "building_name": "Villa Isola",
        "information_type": "architect"
    }
)

print("\nTEST 1 - ARGUMEN NORMAL")
print("Status:", result["status"])
assert result["status"] == "success"


# TEST 2: Format JSON rusak.
result, arguments, error = process_function_call(
    "get_building_information",
    '{"building_name": "Villa Isola", "information_type": }'
)

print("\nTEST 2 - JSON TIDAK VALID")
print("Status:", result["status"])
print("Pesan:", result["message"])
assert result["status"] == "error"
assert error is not None


# TEST 3: Parameter fungsi tidak dikenal.
result, arguments, error = process_function_call(
    "get_building_information",
    {
        "building_name": "Villa Isola",
        "information_type": "architect",
        "invalid_parameter": "test"
    }
)

print("\nTEST 3 - PARAMETER TIDAK VALID")
print("Status:", result["status"])
print("Pesan:", result["message"])
assert result["status"] == "error"


# TEST 4: Nama fungsi tidak dikenal.
result, arguments, error = process_function_call(
    "unknown_function",
    {
        "building_name": "Villa Isola",
        "information_type": "architect"
    }
)

print("\nTEST 4 - NAMA FUNGSI TIDAK DIKENAL")
print("Status:", result["status"])
print("Pesan:", result["message"])
assert result["status"] == "error"


print("\n" + "=" * 55)
print("SEMUA PENGUJIAN BERHASIL")
print("=" * 55)
