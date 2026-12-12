
import socket
import json

from error_injection import inject_error, ERROR_NAMES

HOST = "127.0.0.1"
PORT = 5000
MONITOR_PORT = 5001


def select_error():
    print("\nERROR INJECTION MENU")
    print("-" * 40)
    print("0 - No Error")
    print("1 - Character Substitution")
    print("2 - Character Insertion")
    print("3 - Burst Error")

    while True:
        choice = input("\nSelect error type (0-3): ").strip()

        if choice in ERROR_NAMES:
            return choice

        print("Invalid choice. Try again.")


def main():
    print("=" * 55)
    print("SERVER - IoT GATEWAY")
    print("=" * 55)

    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as server_socket:

        server_socket.bind((HOST, PORT))
        server_socket.listen(1)

        print(f"Server listening on {HOST}:{PORT}")
        print("Waiting for Client 1...")

        connection, address = server_socket.accept()

        with connection:
            print("\nClient 1 connected:", address)

            with connection.makefile("rb") as stream:
                message = stream.readline()

            if not message:
                print("No packet received.")
                return

            packet = json.loads(message.decode("utf-8"))

    print("\nOriginal packet:")
    print(json.dumps(packet))

    original_data = packet["DATA"]

    # Select and apply error
    choice = select_error()
    corrupted_data = inject_error(original_data, choice)

    # Modify ONLY the DATA field
    packet["DATA"] = corrupted_data

    print("\n" + "=" * 55)
    print("ERROR INJECTION RESULTS")
    print("=" * 55)

    print("Error type:", ERROR_NAMES[choice])
    print("Original data: ", original_data)
    print("Forwarded data:", corrupted_data)
    print("Original length:", len(original_data))
    print("Forwarded length:", len(corrupted_data))

    print("\nOriginal control information preserved:")
    print("Parity:", packet["PARITY"])
    print("Hamming:", packet["HAMMING"])
    print(f"Checksum: 0x{packet['CHECKSUM']:04X}")

    # Forward packet to Client 2
    forwarded_message = json.dumps(packet) + "\n"

    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as monitor_socket:

        monitor_socket.connect((HOST, MONITOR_PORT))

        print("\nConnected to Client 2.")
        print("Local address:", monitor_socket.getsockname())
        print("Receiver address:", monitor_socket.getpeername())

        monitor_socket.sendall(
            forwarded_message.encode("utf-8")
        )

        print("\nForwarded packet:")
        print(forwarded_message.strip())

    print("\nPacket forwarded successfully.")
    print("Connection closed.")


if __name__ == "__main__":
    main()
