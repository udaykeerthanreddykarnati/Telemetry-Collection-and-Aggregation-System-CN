# Telemetry Collection and Aggregation System

## 1. Introduction

This project implements a distributed telemetry system where multiple clients continuously send system metrics such as CPU and memory usage to a central server. The server processes this data in real time and evaluates network performance metrics including latency, throughput, and packet loss.

The system is designed to handle high-rate data ingestion, support multiple clients, and simulate real-world unreliable network conditions.

---

## 2. System Architecture

The system is divided into two logical layers:

### Data Plane (UDP)

* Responsible for telemetry data transmission
* Connectionless and fast
* Suitable for high-frequency data streaming

### Control Plane (TCP + TLS)

* Responsible for secure authentication
* Reliable and encrypted communication

```
Client → UDP → Server (Telemetry Data)
Client → TCP + TLS → Server (Authentication)
```

---

## 3. System Workflow

1. Client starts and initializes connection
2. Client connects to server using TCP + TLS
3. Server authenticates the client
4. Client begins sending telemetry data via UDP
5. Server receives packets continuously
6. Server processes, aggregates, and computes metrics
7. Server displays real-time statistics

---

## 4. Key Features

### 4.1 Multi-Client Support

* Multiple clients can run simultaneously
* Each client is identified by a unique ID

---

### 4.2 High-Rate Packet Ingestion

* Clients send telemetry data continuously
* Server processes incoming packets without blocking

---

### 4.3 Sequence Tracking

Each packet contains a sequence number:

```
seq
```

Server tracks sequence progression for each client.

---

### 4.4 Packet Loss Detection

If sequence numbers are not continuous:

```
expected_seq != received_seq
```

The difference is counted as lost packets.

---

### 4.5 Latency Measurement

Each packet contains a timestamp:

```
ts
```

Latency is computed as:

```
latency = server_receive_time - client_timestamp
```

---

### 4.6 Throughput Calculation

Throughput is calculated as:

```
total_data_received / time
```

Displayed in KB/s.

---

### 4.7 Aggregation

Server computes:

* Average CPU usage
* Average memory usage

---

### 4.8 Real Telemetry Data

* CPU → collected using `psutil.cpu_percent()`
* Memory → collected using `psutil.virtual_memory()`
* Temperature → simulated

---

### 4.9 Security (TLS)

* TLS used for client authentication
* Certificate-based encryption (`server.crt`, `server.key`)
* Prevents unauthorized access

---

### 4.10 Load Testing

* Implemented using `load_testing.py`
* Simulates multiple clients
* Evaluates system scalability

---

### 4.11 Failure Handling

The system handles:

* Packet loss (simulated and detected)
* Invalid or corrupted packets
* TLS handshake failures
* Idle/inactive clients

---

## 5. Technologies Used

| Technology  | Purpose                |
| ----------- | ---------------------- |
| Python      | Core implementation    |
| UDP sockets | Telemetry transmission |
| TCP sockets | Authentication         |
| SSL/TLS     | Secure communication   |
| threading   | Concurrency            |
| psutil      | System metrics         |

---

## 6. Project Structure

```
telemetry_project/
├── server.py           # Server implementation
├── client.py           # Telemetry client
├── load_testing.py     # Load generator
├── server.crt          # TLS certificate
├── server.key          # TLS private key
└── README.md
```

---

## 7. Setup Instructions

### Install dependency

```
pip3 install psutil --break-system-packages
```

### Generate SSL certificate

```
openssl req -x509 -newkey rsa:2048 -keyout server.key -out server.crt -days 365 -nodes
```

---

## 8. Running the System

### Start Server

```
python3 server.py
```

---

### Run Clients (Same Machine)

```
python3 client.py --server 127.0.0.1 --id client1
python3 client.py --server 127.0.0.1 --id client2
```

---

### Run Across Multiple Devices

1. Connect all devices to the same network
2. Find server IP:

```
ipconfig getifaddr en0
```

3. Run client:

```
python3 client.py --server <SERVER_IP> --id client1
```

---

### Load Testing

```
python3 load_testing.py --server <SERVER_IP> --clients 5
```

---

## 9. Metrics Displayed

Server outputs:

* Packets received
* Packets lost
* Packet loss percentage
* Latency (avg, min, max)
* Throughput (KB/s)
* Aggregated CPU and memory
* Idle time per client

---

## 10. Performance Evaluation

### Test Setup

* 1 server
* 2–5 clients
* Same network

---

### Results

| Clients | Packets | Loss (%) | Latency (ms) | Throughput |
| ------- | ------- | -------- | ------------ | ---------- |
| 2       | ~2000+  | 10–13%   | 0.18–0.22    | ~10 KB/s   |
| 5       | ~5000+  | 12–18%   | 0.20–0.35    | ~9–11 KB/s |

---

### Observations

* Latency remains low (<1 ms)
* Throughput is stable per client
* Packet loss increases slightly under load
* System handles multiple clients efficiently

---

## 11. Design Decisions

* UDP chosen for fast, low-latency data transmission
* TCP + TLS used for secure authentication
* Sequence numbers used for packet loss detection
* Timestamps used for latency calculation
* Multithreading used for concurrent processing

---

## 12. Limitations

* UDP does not guarantee delivery
* No retransmission mechanism
* Temperature values are simulated
* Performance depends on network conditions

---

## 13. Demo Steps

1. Start server
2. Start multiple clients
3. Run load testing
4. Observe:

   * increasing packets
   * latency values
   * packet loss
   * multiple clients

---

## 14. Conclusion

This system demonstrates a scalable telemetry pipeline capable of real-time data collection, secure communication, and performance evaluation. It balances speed (UDP) and security (TLS), making it suitable for real-time monitoring applications.
