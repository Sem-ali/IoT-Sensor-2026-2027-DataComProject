
import socket
import json

from error_detection import (
    parity_bit,
    hamming_code,
    internet_checksum
)

HOST = "127.0.0.1"
PORT = 5000

SENSOR_ID = "SENSOR01"

DATA = "TEMP=28.5;HUM=65;AIR=42"


def main():
    print("=" * 55)
    print("CLIENT 1 - IoT SENSOR NODE")
    print("=" * 55)

    # Calculate error detection information
    parity = parity_bit(DATA)
    hamming = hamming_code(DATA)
    checksum = internet_checksum(DATA)

    # Create application-layer packet
    packet = {
        "SENSOR_ID": SENSOR_ID,
        "DATA": DATA,
        "PARITY": parity,
        "HAMMING": hamming,
        "CHECKSUM": checksum
    }

    print("Sensor ID:", SENSOR_ID)
    print("Original data:", DATA)
    print("Parity bit:", parity)
    print("Hamming parity bits:", hamming)
    print(f"Internet checksum: 0x{checksum:04X}")

    message = json.dumps(packet) + "\n"

    # Establish TCP connection
    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as client_socket:

        client_socket.connect((HOST, PORT))

        print("\nConnected to Server.")
        print("Local address:", client_socket.getsockname())
        print("Server address:", client_socket.getpeername())

        client_socket.sendall(message.encode("utf-8"))

        print("\nTransmitted packet:")
        print(message.strip())

    print("\nData sent successfully.")
    print("Connection closed.")


if __name__ == "__main__":
    main()
