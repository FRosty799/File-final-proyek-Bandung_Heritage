
import json

from building_tools import get_building_information


def convert_function_arguments(arguments):

    if isinstance(arguments, dict):
        return arguments

    if isinstance(arguments, str):

        parsed = json.loads(arguments)

        if isinstance(parsed, dict):
            return parsed

        raise ValueError(
            "Argumen Function Calling harus berupa dictionary."
        )

    if hasattr(arguments, "model_dump"):

        parsed = arguments.model_dump()

        if isinstance(parsed, dict):
            return parsed

    if hasattr(arguments, "dict"):

        parsed = arguments.dict()

        if isinstance(parsed, dict):
            return parsed

    raise ValueError(
        "Format argumen Function Calling tidak valid."
    )


def process_function_call(function_name, raw_arguments):

    function_arguments = {}

    # Mengonversi argumen.
    try:

        function_arguments = convert_function_arguments(
            raw_arguments
        )

    except Exception as e:

        return (
            {
                "status": "error",
                "message": (
                    "Argumen Function Calling "
                    "tidak dapat diproses."
                )
            },
            {},
            str(e)
        )

    # Memeriksa nama fungsi.
    if function_name != "get_building_information":

        return (
            {
                "status": "error",
                "message": "Nama fungsi tidak dikenal."
            },
            function_arguments,
            None
        )

    # Menjalankan fungsi.
    try:

        result = get_building_information(
            **function_arguments
        )

        return result, function_arguments, None

    except Exception as e:

        return (
            {
                "status": "error",
                "message": (
                    "Fungsi gagal dijalankan: " + str(e)
                )
            },
            function_arguments,
            str(e)
        )
