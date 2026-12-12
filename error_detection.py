
# Error Detection Algorithms

PARITY_POSITIONS = [1, 2, 4, 8]
DATA_POSITIONS = [3, 5, 6, 7, 9, 10, 11, 12]


# 1. Even Parity Bit
def parity_bit(data):
    binary_data = "".join(
        format(byte, "08b") for byte in data.encode("utf-8")
    )
    return binary_data.count("1") % 2


# 2. Hamming (12,8) Encoding
def hamming_encode(byte):
    bits = format(byte, "08b")
    code = [0] * 13

    for i, position in enumerate(DATA_POSITIONS):
        code[position] = int(bits[i])

    for p in PARITY_POSITIONS:
        parity = 0

        for position in range(1, 13):
            if position & p:
                parity ^= code[position]

        code[p] = parity

    return "".join(str(bit) for bit in code[1:])


# Generate Hamming parity information
def hamming_code(data):
    controls = []

    for byte in data.encode("utf-8"):
        code = hamming_encode(byte)

        parity = "".join(
            code[p - 1] for p in PARITY_POSITIONS
        )

        controls.append(parity)

    return controls


# Hamming syndrome calculation
def hamming_syndrome(code):
    syndrome = 0

    for p in PARITY_POSITIONS:
        parity = 0

        for position in range(1, 13):
            if position & p:
                parity ^= code[position]

        if parity != 0:
            syndrome += p

    return syndrome


# Hamming Error Detection and Correction
def hamming_check(data, original_controls):
    received_bytes = data.encode("utf-8")

    if len(received_bytes) != len(original_controls):
        return (
            False,
            None,
            ["Length mismatch. Correction not supported."]
        )

    error_detected = False
    correction_possible = True
    corrected_bytes = bytearray()
    details = []

    for index, byte in enumerate(received_bytes):
        bits = format(byte, "08b")
        code = [0] * 13

        for i, position in enumerate(DATA_POSITIONS):
            code[position] = int(bits[i])

        for i, position in enumerate(PARITY_POSITIONS):
            code[position] = int(
                original_controls[index][i]
            )

        syndrome = hamming_syndrome(code)

        if syndrome != 0:
            error_detected = True

            details.append(
                f"Byte {index + 1}: "
                f"syndrome = {syndrome}"
            )

            if syndrome in DATA_POSITIONS:
                code[syndrome] ^= 1

                details.append(
                    f"Possible correction at bit {syndrome}"
                )
            else:
                correction_possible = False

                details.append(
                    "No valid single-data-bit correction."
                )

        corrected_bits = "".join(
            str(code[p]) for p in DATA_POSITIONS
        )

        corrected_bytes.append(int(corrected_bits, 2))

    if not correction_possible:
        return not error_detected, None, details

    try:
        corrected_data = corrected_bytes.decode("utf-8")
    except UnicodeDecodeError:
        corrected_data = None

    return not error_detected, corrected_data, details


# 3. Internet Checksum (16-bit)
def internet_checksum(data):
    data_bytes = data.encode("utf-8")

    if len(data_bytes) % 2 != 0:
        data_bytes += b"\x00"

    total = 0

    for i in range(0, len(data_bytes), 2):
        word = (data_bytes[i] << 8) + data_bytes[i + 1]

        total += word

        while total > 0xFFFF:
            total = (total & 0xFFFF) + (total >> 16)

    return (~total) & 0xFFFF


# Standalone test
if __name__ == "__main__":
    data = "TEMP=28.5;HUM=65;AIR=42"

    print("Data:", data)
    print("Parity:", parity_bit(data))
    print("Hamming:", hamming_code(data))
    print("Checksum:", hex(internet_checksum(data)))
