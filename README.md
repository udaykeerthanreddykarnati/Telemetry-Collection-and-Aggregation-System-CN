# Telemetry Collection and Aggregation System

## Overview

A distributed telemetry system where multiple clients continuously send system data (CPU, memory) to a central server using UDP. The system ensures both performance and security by combining fast data transmission with encryption and secure authentication.

---

## Architecture

The system is divided into two layers:

* **UDP (Data Plane)** → telemetry data transmission
* **TCP + TLS (Control Plane)** → secure client authentication
* **Fernet Encryption** → secure UDP payloads

```id="n3x7j1"
Client → Encrypt → UDP → Server → Decrypt
Client → TCP + TLS → Server (Authentication)
```

---

## Features

### Core Functionality

* Multiple concurrent clients
* Continuous telemetry streaming
* Real-time server monitoring

### Data Processing

* Sequence tracking
* Packet loss detection
* Latency calculation
* Throughput measurement
* Aggregation of CPU and memory

### Security

* TLS-based client authentication
* Symmetric encryption (Fernet) for UDP data
* Prevents unauthorized access and data tampering

### Performance & Scalability

* High-rate packet ingestion
* Load testing using multiple clients
* Real-time performance metrics

### Failure Handling

* Simulated packet loss
* Invalid packet handling
* TLS failure handling
* Idle client detection

---

## Technologies Used

* Python
* UDP sockets (`SOCK_DGRAM`)
* TCP sockets (`SOCK_STREAM`)
* SSL/TLS (`ssl`)
* Fernet encryption (`cryptography`)
* Multithreading
* psutil

---

## Project Structure

```id="y8r4s2"
telemetry_project/
├── server2.py           # Secure server (decrypts UDP data)
├── client2.py           # Secure client (encrypts UDP data)
├── load_testing2.py     # Load testing tool
├── server.crt           # TLS certificate
├── server.key           # TLS private key
└── README.md
```

---

## Setup

### Install dependencies

```id="eq6m9c"
pip3 install psutil cryptography --break-system-packages
```

---

### Generate SSL certificate

```id="rw3t5m"
openssl req -x509 -newkey rsa:2048 -keyout server.key -out server.crt -days 365 -nodes
```

---

## How It Works

1. Client authenticates with server using TLS (TCP)
2. Client generates telemetry data
3. Data is encrypted using Fernet
4. Encrypted data is sent via UDP
5. Server receives and decrypts data
6. Server processes and displays metrics

---

## Running the System

### Start Server

```id="q3r2fd"
python3 server2.py
```

---

### Run Client

```id="x4j6lp"
python3 client2.py --server <SERVER_IP> --id client1
```

---

### Run Multiple Clients

```id="r8h2bn"
python3 load_testing2.py --server <SERVER_IP> --clients 5
```

---

## Metrics Displayed

The server outputs:

* Packets received
* Packet loss (%)
* Latency (avg, min, max)
* Throughput (KB/s)
* Aggregated CPU and memory
* Idle time per client

---

## Performance Evaluation

### Results

| Clients | Packet Loss | Latency       | Throughput |
| ------- | ----------- | ------------- | ---------- |
| 2       | ~10–13%     | ~0.18–0.22 ms | ~10 KB/s   |
| 5       | ~12–18%     | ~0.20–0.35 ms | ~9–11 KB/s |

### Observations

* Latency remains low and stable
* Throughput scales with number of clients
* Packet loss occurs due to UDP and simulation
* System handles multiple clients efficiently

---

## Design Decisions

* UDP used for fast telemetry streaming
* TCP + TLS used for secure authentication
* Fernet used to encrypt UDP data
* Sequence numbers used for loss detection
* Timestamps used for latency calculation
* Multithreading used for concurrency

---

## Limitations

* UDP does not guarantee delivery
* Encryption adds slight overhead
* Temperature values are simulated

---

## Demo Flow

1. Start server
2. Start multiple clients
3. Run load testing
4. Observe real-time metrics and performance

---

## Conclusion

This system demonstrates a secure and scalable telemetry pipeline with real-time monitoring. It combines high-performance UDP communication with encryption and TLS-based authentication, ensuring both speed and data security.
