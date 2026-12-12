# IoT Sensor Data Transmission, Error Detection & Network Analysis

A Python-based IoT communication simulation demonstrating TCP client-server communication, error detection techniques, controlled data corruption, and network packet analysis using Wireshark.

## Table of Contents

- [Overview](#overview)
- [Project Objectives](#project-objectives)
- [System Architecture](#system-architecture)
- [Technologies Used](#technologies-used)
- [Error Detection Methods](#error-detection-methods)
- [Error Injection Methods](#error-injection-methods)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Testing Scenarios](#testing-scenarios)
- [Wireshark Network Analysis](#wireshark-network-analysis)
- [Experimental Results](#experimental-results)
- [Limitations](#limitations)
- [Contributors](#contributors)

---

## Overview

This project simulates an IoT sensor communication system in which sensor data is transmitted from a sensor node to a monitoring center through an intermediate gateway.

The system consists of three independent Python applications:

1. **Client 1 – IoT Sensor Node:** Generates sensor data and calculates error-detection control information before transmission.
2. **Server – IoT Gateway:** Receives the transmitted packet, optionally introduces controlled data corruption, and forwards the packet to the monitoring center.
3. **Client 2 – IoT Monitoring Center:** Receives the forwarded packet, recalculates the error-detection values, and compares them with the original control information to identify possible corruption.

TCP is used for reliable communication between the applications, while Wireshark is used to capture and analyze the network traffic.

The project demonstrates how different error-detection techniques behave under different corruption scenarios and how application-layer data can be inspected at the packet level.

## Project Objectives

The main objectives are:

- Implement TCP communication using Python socket programming.
- Simulate communication between an IoT sensor, gateway, and monitoring center.
- Implement three error-detection techniques at the sender and receiver.
- Introduce controlled corruption at the intermediate gateway.
- Preserve the original error-detection control information during data corruption.
- Compare the detection capabilities of the implemented algorithms.
- Analyze TCP communication, handshakes, headers, and transmitted payloads using Wireshark.

## System Architecture

The application uses a three-component architecture with two separate TCP connections.

```text
             TCP Connection 1
          127.0.0.1:5000

+------------------+       +------------------+
|                  |       |                  |
|     CLIENT 1     | ----> |      SERVER      |
|                  |       |                  |
|  IoT Sensor Node |       |   IoT Gateway    |
|                  |       |                  |
| Generate Data    |       | Receive Packet   |
| Calculate Checks |       | Inject Error     |
| Send JSON Packet |       | Forward Packet   |
|                  |       |                  |
+------------------+       +--------+---------+
                                    |
                                    |
                             TCP Connection 2
                           127.0.0.1:5001
                                    |
                                    v
                           +------------------+
                           |                  |
                           |     CLIENT 2     |
                           |                  |
                           | Monitoring Center|
                           |                  |
                           | Receive JSON     |
                           | Recalculate      |
                           | Compare Results  |
                           | Detect Errors    |
                           |                  |
                           +------------------+
```

### Communication Flow

**Step 1 – Sensor Data Generation**

Client 1 generates the following example sensor data:

```text
TEMP=28.5;HUM=65;AIR=42
```

It calculates the three error-detection control values and packages them into a JSON message.

**Step 2 – Transmission to Gateway**

Client 1 establishes a TCP connection with the Server at:

```text
127.0.0.1:5000
```

The packet is transmitted using JSON serialization and newline-based message framing.

**Step 3 – Error Injection**

The Server receives the packet and presents an interactive menu allowing the user to select one of four options:

- No Error
- Character Substitution
- Character Insertion
- Burst Error

When corruption is selected, only the `DATA` field is modified. The original error-detection control information is preserved.

**Step 4 – Forwarding to Monitoring Center**

The Server establishes a second TCP connection with Client 2 at:

```text
127.0.0.1:5001
```

The forwarded JSON packet contains the received sensor data and the original control information.

**Step 5 – Error Detection**

Client 2 recalculates the three error-detection values using the received data and compares them with the original values.

It displays the result of each algorithm and provides an overall error-detection result.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Python Socket | TCP client-server communication |
| TCP | Reliable transport-layer communication |
| JSON | Application-layer packet structure |
| Wireshark | Network packet capture and analysis |
| Npcap Loopback Adapter | Capturing localhost traffic |
| VS Code | Development environment |

The implementation uses Python's standard library, so no external Python packages are required.

## Error Detection Methods

Three error-detection techniques are implemented in both Client 1 and Client 2.

### 1. Parity Bit

The project implements even parity.

The sender calculates the parity bit based on the number of binary `1` bits in the transmitted data.

- If the number of `1` bits is even, the parity bit is `0`.
- If the number of `1` bits is odd, the parity bit is `1`.

The receiver recalculates the parity bit and compares it with the original value.

**Limitation:** Single parity cannot detect every corruption pattern. In particular, an even number of bit changes can leave the overall parity unchanged.

### 2. Hamming Code (12,8)

The project implements a Hamming (12,8) encoding scheme for individual data bytes.

Each 8-bit data byte is encoded using four parity bits.

Parity positions:

```text
1, 2, 4, 8
```

Data positions:

```text
3, 5, 6, 7, 9, 10, 11, 12
```

The receiver recalculates the Hamming parity information and uses syndrome calculations to identify inconsistencies.

The implementation also checks whether the received data length matches the original control information.

It can identify certain single-bit error locations, but reliable correction is not guaranteed for multiple-bit corruption.

### 3. Internet Checksum

The project implements a 16-bit Internet Checksum using one's-complement arithmetic.

The calculation includes:

1. Converting the data into bytes.
2. Dividing the data into 16-bit words.
3. Padding the final word when the data length is odd.
4. Adding the words.
5. Applying carry wraparound.
6. Performing the one's complement operation.

The receiver recalculates the checksum and compares it with the original checksum.

A difference indicates that the received data may have been corrupted.

## Error Injection Methods

The Server provides three corruption techniques and one baseline option.

### 1. No Error

The original sensor data is forwarded without modification.

```text
Original:
TEMP=28.5;HUM=65;AIR=42

Forwarded:
TEMP=28.5;HUM=65;AIR=42
```

Expected result: All three detection methods report `DATA OK`.

### 2. Character Substitution

A character sequence is replaced with another value.

```text
Original:
TEMP=28.5;HUM=65;AIR=42

Corrupted:
TEMP=28.5;HUM=85;AIR=42
```

Expected result: All three detection methods identify the corruption.

### 3. Character Insertion

An additional character is inserted into the humidity value.

```text
Original:
TEMP=28.5;HUM=65;AIR=42

Corrupted:
TEMP=28.5;HUM=695;AIR=42
```

Expected result:

- Parity Bit: May fail to detect the corruption.
- Hamming Code: Detects the message length mismatch.
- Internet Checksum: Detects the checksum mismatch.

### 4. Burst Error

A contiguous group of characters in the temperature value is replaced.

```text
Original:
TEMP=28.5;HUM=65;AIR=42

Corrupted:
TEMP=91.7;HUM=65;AIR=42
```

This is a character-level burst-like corruption scenario.

Expected result:

- Parity Bit: May fail to detect the corruption.
- Hamming Code: Detects the corruption.
- Internet Checksum: Detects the corruption.

## Project Structure

```text
DataCommunicationProject/
│
├── client1.py
├── server.py
├── client2.py
│
├── error_detection.py
├── error_injection.py
│
├── ScreenShots/
│   ├── 01_No_Error.png
│   ├── 02_Character_Substitution.png
│   ├── 03_Character_Insertion.png
│   ├── 04_Burst_Error.png
│   ├── 05_Client1_Server_Handshake.png
│   ├── 06_Server_Client2_Handshake.png
│   ├── 07_Original_Payload.png
│   └── 08_Corrupted_Payload.png
│
├── project_capture_final.pcapng
│
├── Project_Report.pdf
│
└── README.md
```

The screenshot directory contains visual evidence of the test scenarios and Wireshark analysis. The PCAPNG file contains captured network traffic for further inspection.

## Installation and Setup

Follow these steps to run the project on your local environment.

### Prerequisites

Make sure you have:

- Python 3.10 or newer.
- Git.
- A code editor or terminal.
- Wireshark (optional, for network traffic analysis).

The project uses Python's built-in modules, so installing additional packages is not necessary.

### 1. Clone the Repository

Open a terminal and execute:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```

Replace the repository URL with the actual GitHub repository URL.

### 2. Navigate to the Project Directory

```bash
cd DataCommunicationProject
```

### 3. Verify Python Installation

On Windows:

```powershell
py --version
```

On Linux or macOS:

```bash
python3 --version
```

If Python is not installed, download it from:

https://www.python.org/downloads/

**Windows note:** The `py` launcher can be used even when the `python` command is not available in the system PATH.

### 4. No Additional Dependencies Required

The project uses standard Python modules, including:

- `socket`
- `json`

There is no `requirements.txt` installation step for the current implementation.

## Running the Application

The three applications must run simultaneously in three separate terminals.

**Important:** Start the applications in the correct order because Client 2 and the Server wait for incoming TCP connections.

### Terminal 1 – Start Client 2

Client 2 must be started first because it listens for the Server's connection on port `5001`.

```bash
py client2.py
```

On Linux or macOS:

```bash
python3 client2.py
```

Expected output:

```text
CLIENT 2 - IoT MONITORING CENTER

Listening on 127.0.0.1:5001
Waiting for Server...
```

### Terminal 2 – Start the Server

Open another terminal:

```bash
py server.py
```

On Linux or macOS:

```bash
python3 server.py
```

Expected output:

```text
SERVER - IoT GATEWAY

Server listening on 127.0.0.1:5000
Waiting for Client 1...
```

### Terminal 3 – Start Client 1

Open a third terminal:

```bash
py client1.py
```

On Linux or macOS:

```bash
python3 client1.py
```

Client 1 generates the sensor data, calculates the three control values, and transmits the packet to the Server.

### Select an Error Scenario

After Client 1 connects, the Server displays:

```text
ERROR INJECTION MENU
----------------------------------------
0 - No Error
1 - Character Substitution
2 - Character Insertion
3 - Burst Error

Select error type (0-3):
```

Enter the desired option.

For example:

```text
1
```

The Server applies character substitution and forwards the packet to Client 2.

Client 2 then displays the results of all three error-detection algorithms.

**Note:** Each application run handles one transmission. To test another scenario, restart the three programs in the same order.

## Testing Scenarios

The following test cases can be reproduced by selecting the corresponding Server menu option.

| Test | Server Option | Expected behavior |
|---|---:|---|
| No Error | 0 | All methods report DATA OK |
| Character Substitution | 1 | All methods detect corruption |
| Character Insertion | 2 | Hamming and Checksum detect; Parity may miss |
| Burst Error | 3 | Hamming and Checksum detect; Parity may miss |

### Example Sensor Packet

The original JSON packet has the following structure:

```json
{
  "SENSOR_ID": "SENSOR01",
  "DATA": "TEMP=28.5;HUM=65;AIR=42",
  "PARITY": 1,
  "HAMMING": ["0001", "1100", "0101"],
  "CHECKSUM": 62526
}
```

The Hamming array shown above is abbreviated for illustration. The actual application generates one Hamming parity entry for each data byte.

## Wireshark Network Analysis

Wireshark is used to capture and analyze communication between the three applications.

Since all applications communicate through localhost, select:

```text
Adapter for loopback traffic capture
```

### 1. Start Packet Capture

1. Open Wireshark.
2. Select the loopback capture adapter.
3. Start capturing before launching the Python applications.
4. Run the three applications and complete a test scenario.
5. Stop the capture after communication finishes.

### 2. Apply the Display Filter

Use the following Wireshark display filter:

```text
tcp.port == 5000 || tcp.port == 5001
```

This filter displays TCP packets associated with the two project connections.

### 3. Analyze the TCP Three-Way Handshake

The first connection is established between Client 1 and the Server:

```text
Client 1 → Server: SYN
Server → Client 1: SYN, ACK
Client 1 → Server: ACK
```

The second connection is established between the Server and Client 2:

```text
Server → Client 2: SYN
Client 2 → Server: SYN, ACK
Server → Client 2: ACK
```

Inspect the packets to identify:

- Source and destination IP addresses.
- Source and destination ports.
- TCP sequence numbers.
- TCP acknowledgment numbers.
- TCP flags.
- TCP header length.
- TCP payload length.

### 4. Inspect Application Data

To inspect the transmitted JSON packet:

1. Select a TCP packet containing application data.
2. Right-click the packet.
3. Select **Follow → TCP Stream**.
4. Inspect the JSON message.

This allows you to examine the actual sensor data and the associated error-detection control information.

### 5. Compare Original and Corrupted Data

Capture a No Error scenario and a corruption scenario separately.

Inspect the forwarded TCP payloads and compare:

- The original `DATA` field.
- The corrupted `DATA` field.
- The preserved `PARITY` value.
- The preserved `HAMMING` values.
- The preserved `CHECKSUM` value.

This demonstrates how the gateway modifies application-layer data before forwarding it through a separate TCP connection.

### 6. Understand TCP Reliability

TCP provides reliable, ordered byte-stream delivery between its endpoints using mechanisms such as:

- Sequence numbers.
- Acknowledgments.
- Retransmission.
- TCP checksums.
- Connection establishment and termination.

An important distinction in this project is that the Server deliberately modifies the application data before forwarding it to Client 2.

TCP can reliably deliver the modified data because the corruption occurs at the application layer before the second TCP transmission. TCP does not independently know that the sensor data was altered by the gateway.

## Experimental Results

The implemented scenarios produced the following results during testing:

| Error Scenario | Parity Bit | Hamming Code | Internet Checksum |
|---|---|---|---|
| No Error | DATA OK | DATA OK | DATA OK |
| Character Substitution | Detected | Detected | Detected |
| Character Insertion | Not detected | Detected | Detected |
| Burst Error | Not detected | Detected | Detected |

### Detection Performance

Based on the three tested corruption scenarios:

| Detection Method | Detected Scenarios | Detection Rate |
|---|---:|---:|
| Parity Bit | 1 / 3 | 33.33% |
| Hamming Code | 3 / 3 | 100% |
| Internet Checksum | 3 / 3 | 100% |

These percentages represent the outcomes of the specific test cases implemented in this project. They should not be interpreted as universal performance guarantees for the algorithms.

### Important Observations

- The No Error scenario confirms that all three detection methods produce matching results when the data remains unchanged.
- Character Substitution is detected by all three methods.
- Character Insertion demonstrates the limitation of single parity, which can miss certain changes.
- Burst Error demonstrates that multiple-bit corruption can produce Hamming syndromes that are not suitable for reliable correction.
- The Internet Checksum detects all three corruption scenarios tested in this implementation.

## Limitations

The project is an educational simulation and has several limitations:

1. Sensor data is generated locally rather than collected from physical IoT hardware.
2. Communication takes place through localhost rather than a real network.
3. Error injection is performed at the application layer.
4. The Hamming implementation does not guarantee reliable correction of multiple-bit errors.
5. Parity Bit cannot detect every possible corruption pattern.
6. Internet Checksum provides error detection but does not guarantee detection of every possible data modification.
7. The project uses a predefined sensor message rather than a continuous real-time data stream.

## Contributors

This project was developed as a group assignment for the **Data Communication Systems** course.

The project demonstrates practical concepts related to:

- TCP communication.
- Socket programming.
- Error detection.
- Data corruption.
- Network protocols.
- Packet analysis using Wireshark.

---

**Academic Project – Data Communication Systems**

*Developed for educational and practical learning purposes.*
