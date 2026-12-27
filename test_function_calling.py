
import os

from dotenv import load_dotenv
from google import genai

from building_tools import (
    BUILDING_TOOL,
    get_building_information
)


# ==================================================
# 1. KONFIGURASI
# ==================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY tidak ditemukan di file .env."
    )

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ==================================================
# 2. MEMBACA NILAI DARI OBJECT ATAU DICTIONARY
# ==================================================

def get_field(obj, field, default=None):

    if isinstance(obj, dict):
        return obj.get(field, default)

    return getattr(obj, field, default)


def get_step_type(step):

    value = get_field(step, "type")

    return getattr(value, "value", value)


def convert_arguments(arguments):

    if isinstance(arguments, dict):
        return arguments

    if hasattr(arguments, "model_dump"):
        return arguments.model_dump()

    if hasattr(arguments, "dict"):
        return arguments.dict()

    return {}


# ==================================================
# 3. MENGAMBIL TEKS JAWABAN GEMINI
# ==================================================

def extract_output_text(interaction):

    answer = getattr(
        interaction,
        "output_text",
        None
    )

    if isinstance(answer, str) and answer.strip():
        return answer.strip()

    extracted_parts = []

    for step in getattr(interaction, "steps", None) or []:

        if get_step_type(step) != "model_output":
            continue

        content_blocks = get_field(
            step,
            "content",
            []
        ) or []

        for block in content_blocks:

            if get_step_type(block) != "text":
                continue

            block_text = get_field(
                block,
                "text",
                None
            )

            if isinstance(block_text, str) and block_text.strip():
                extracted_parts.append(block_text.strip())

    return "\n".join(extracted_parts)


# ==================================================
# 4. PERTANYAAN PENGUJIAN
# ==================================================

prompt = """
Kamu adalah Bandung Heritage.

Pengguna bertanya:
Siapa arsitek Villa Isola?

Gunakan fungsi get_building_information untuk mengambil
informasi arsitek Villa Isola.

Jangan menjawab berdasarkan perkiraan.

Setelah mendapatkan hasil fungsi, berikan jawaban singkat
dalam Bahasa Indonesia.

Sertakan ID sumber yang tersedia dalam hasil fungsi.
Contoh format sitasi: [VI1] [VI2].
"""


# ==================================================
# 5. PEMANGGILAN GEMINI PERTAMA
# ==================================================

print("=" * 55)
print("PENGUJIAN FUNCTION CALLING BANDUNG HERITAGE")
print("=" * 55)

interaction = client.interactions.create(

    model=MODEL_NAME,

    input=prompt,

    tools=[BUILDING_TOOL],

    store=False,

    timeout=30
)


# Menyimpan input pengguna sebagai step pertama.
# Semua step yang dibuat Gemini akan ditambahkan
# ke daftar ini untuk pemanggilan selanjutnya.

history = [
    {
        "type": "user_input",
        "content": [
            {
                "type": "text",
                "text": prompt
            }
        ]
    }
]


# ==================================================
# 6. MENANGANI FUNCTION CALL
# ==================================================

used_sources = []

tool_rounds = 0
max_tool_rounds = 3

while True:

    current_steps = list(
        getattr(interaction, "steps", None) or []
    )

    # Mempertahankan seluruh step dari Gemini,
    # termasuk thought dan signature.
    history.extend(current_steps)

    # Mencari permintaan pemanggilan fungsi.
    function_calls = [
        step
        for step in current_steps
        if get_step_type(step) == "function_call"
    ]

    # Jika tidak ada function call,
    # berarti Gemini sudah memberikan jawaban.
    if not function_calls:

        answer = extract_output_text(interaction)

        if not answer:
            raise RuntimeError(
                "Gemini tidak menghasilkan jawaban akhir."
            )

        print("\nJAWABAN AKHIR GEMINI:")
        print(answer)

        break

    tool_rounds += 1

    if tool_rounds > max_tool_rounds:
        raise RuntimeError(
            "Batas pemanggilan fungsi terlampaui."
        )

    print("\nFUNCTION CALL TERDETEKSI")

    # Menjalankan setiap fungsi yang diminta Gemini.
    for step in function_calls:

        function_name = get_field(
            step,
            "name"
        )

        function_arguments = convert_arguments(
            get_field(step, "arguments", {})
        )

        call_id = get_field(
            step,
            "id"
        )

        print("Nama fungsi:", function_name)
        print("Argumen:", function_arguments)

        # Memastikan fungsi yang dipanggil dikenal.
        if function_name == "get_building_information":

            result = get_building_information(
                **function_arguments
            )

        else:

            result = {
                "status": "error",
                "message": "Fungsi tidak dikenal."
            }

        # Mencatat ID sumber yang digunakan.
        for fact in result.get("facts", []):
            used_sources.extend(
                fact.get("sources", [])
            )

        print("Hasil fungsi:", result)

        # Mengirim hasil fungsi kembali sebagai step.
        history.append(
            {
                "type": "function_result",
                "call_id": call_id,
                "name": function_name,
                "result": result
            }
        )

    # ==================================================
    # 7. MENGIRIM HASIL FUNGSI KEMBALI KE GEMINI
    # ==================================================

    interaction = client.interactions.create(

        model=MODEL_NAME,

        input=history,

        tools=[BUILDING_TOOL],

        store=False,

        timeout=30
    )


# ==================================================
# 8. RINGKASAN PENGUJIAN
# ==================================================

print("\n" + "=" * 55)
print("RINGKASAN PENGUJIAN")
print("=" * 55)

print("Jumlah putaran function calling:", tool_rounds)

print(
    "ID sumber yang digunakan:",
    sorted(set(used_sources))
)

print("Function Calling selesai.")
