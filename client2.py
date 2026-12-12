
import socket
import json

from error_detection import (
    parity_bit,
    hamming_code,
    hamming_check,
    internet_checksum
)

HOST = "127.0.0.1"
PORT = 5001


def result_text(is_valid):
    if is_valid:
        return "DATA OK"
    return "ERROR DETECTED"


def main():
    print("=" * 55)
    print("CLIENT 2 - IoT MONITORING CENTER")
    print("=" * 55)

    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as monitor_socket:

        monitor_socket.bind((HOST, PORT))
        monitor_socket.listen(1)

        print(f"Listening on {HOST}:{PORT}")
        print("Waiting for Server...")

        connection, address = monitor_socket.accept()

        with connection:
            print("\nServer connected:", address)

            with connection.makefile("rb") as stream:
                message = stream.readline()

            if not message:
                print("No packet received.")
                return

            packet = json.loads(message.decode("utf-8"))

    data = packet["DATA"]

    original_parity = packet["PARITY"]
    original_hamming = packet["HAMMING"]
    original_checksum = packet["CHECKSUM"]

    print("\nReceived packet:")
    print(json.dumps(packet))

    print("\nSensor ID:", packet["SENSOR_ID"])
    print("Received data:", data)

    # 1. Parity Bit verification
    calculated_parity = parity_bit(data)
    parity_ok = calculated_parity == original_parity

    print("\n" + "-" * 55)
    print("1. PARITY BIT")
    print("-" * 55)

    print("Original parity:  ", original_parity)
    print("Calculated parity:", calculated_parity)
    print("Result:", result_text(parity_ok))

    # 2. Hamming Code verification
    calculated_hamming = hamming_code(data)

    hamming_ok, corrected_data, details = hamming_check(
        data, original_hamming
    )

    print("\n" + "-" * 55)
    print("2. HAMMING CODE")
    print("-" * 55)

    print("Original Hamming:  ", original_hamming)
    print("Calculated Hamming:", calculated_hamming)
    print("Detection result:", result_text(hamming_ok))

    for detail in details:
        print(detail)

    if hamming_ok:
        print("Correction: Not required.")

    elif corrected_data is None:
        print("Correction: Not possible or unsupported.")

    else:
        print("Correction candidate:", corrected_data)

        print(
            "Correction status: Tentative. "
            "Guaranteed only for single-bit errors per block."
        )

        parity_match = (
            parity_bit(corrected_data) == original_parity
        )

        checksum_match = (
            internet_checksum(corrected_data)
            == original_checksum
        )

        if parity_match and checksum_match:
            print("Candidate passes parity and checksum.")
        else:
            print("Candidate fails additional verification.")

    # 3. Internet Checksum verification
    calculated_checksum = internet_checksum(data)

    checksum_ok = (
        calculated_checksum == original_checksum
    )

    print("\n" + "-" * 55)
    print("3. INTERNET CHECKSUM")
    print("-" * 55)

    print(f"Original checksum:   0x{original_checksum:04X}")
    print(f"Calculated checksum: 0x{calculated_checksum:04X}")
    print("Result:", result_text(checksum_ok))

    # Final comparison
    print("\n" + "=" * 55)
    print("ERROR DETECTION COMPARISON")
    print("=" * 55)

    print(f"{'Method':<25} {'Result'}")
    print("-" * 55)

    print(f"{'Parity Bit':<25} {result_text(parity_ok)}")
    print(f"{'Hamming Code':<25} {result_text(hamming_ok)}")
    print(f"{'Internet Checksum':<25} {result_text(checksum_ok)}")

    print("-" * 55)

    if parity_ok and hamming_ok and checksum_ok:
        print("Overall result: DATA OK")
        print("No error detected by the assigned methods.")
    else:
        print("Overall result: ERROR DETECTED")

    print("\nConnection closed.")


if __name__ == "__main__":
    main()
