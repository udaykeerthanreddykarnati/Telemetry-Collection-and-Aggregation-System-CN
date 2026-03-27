import socket
import ssl
import threading
import json
import time
from collections import defaultdict

UDP_PORT = 9999
TLS_PORT = 8443

clients = defaultdict(lambda: {
    "expected_seq": None,
    "received": 0,
    "lost": 0,
    "latencies": [],
    "payloads": [],
    "bytes": 0,
    "start": None,
    "last_seen": None
})

lock = threading.Lock()


def udp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", UDP_PORT))

    print(f"[udp] telemetry server listening on {UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(4096)
        recv_time = time.time()

        try:
            pkt = json.loads(data.decode())
        except Exception:
            continue

        cid = pkt.get("client_id")
        seq = pkt.get("seq")
        ts = pkt.get("ts")
        payload = pkt.get("payload")

        if cid is None or seq is None or ts is None:
            continue

        with lock:
            c = clients[cid]

            if c["start"] is None:
                c["start"] = recv_time

            if c["expected_seq"] is None:
                c["expected_seq"] = seq

            if seq == c["expected_seq"]:
                c["received"] += 1
                c["expected_seq"] += 1

            elif seq > c["expected_seq"]:
                c["lost"] += seq - c["expected_seq"]
                c["received"] += 1
                c["expected_seq"] = seq + 1

            else:
                c["received"] += 1

            latency = recv_time - ts

            if 0 <= latency <= 5:
                c["latencies"].append(latency)

            if payload:
                c["payloads"].append(payload)

            c["bytes"] += len(data)
            c["last_seen"] = recv_time


def stats_loop():
    while True:
        time.sleep(5)

        with lock:
            print("\n=========== SERVER STATS ===========")

            total_recv = 0
            total_lost = 0

            for cid, s in clients.items():

                recv = s["received"]
                lost = s["lost"]

                total_recv += recv
                total_lost += lost

                lat = s["latencies"][-1000:]

                if lat:
                    avg = sum(lat) / len(lat) * 1000
                    mn = min(lat) * 1000
                    mx = max(lat) * 1000
                else:
                    avg = mn = mx = 0

                elapsed = time.time() - s["start"] if s["start"] else 1
                throughput = (s["bytes"] / elapsed) / 1024

                recent = s["payloads"][-10:]

                cpu = sum(p["cpu"] for p in recent) / len(recent) if recent else 0
                mem = sum(p["mem"] for p in recent) / len(recent) if recent else 0

                idle = time.time() - s["last_seen"] if s["last_seen"] else 0

                print(f"\nClient: {cid}")
                print(f"Packets : recv={recv} lost={lost}")
                print(f"Latency : avg={avg:.3f}ms min={mn:.3f}ms max={mx:.3f}ms")
                print(f"Throughput : {throughput:.2f} KB/s")
                print(f"Payload : cpu~{cpu:.1f}% mem~{mem:.1f}%")
                print(f"Idle : {idle:.1f}s")

            total = total_recv + total_lost
            loss = (total_lost / total * 100) if total else 0

            print("\n-----------------------------------")
            print(f"GLOBAL : recv={total_recv} lost={total_lost} loss={loss:.2f}%")
            print("===================================\n")


def tls_control():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("server.crt", "server.key")

    sock = socket.socket()
    sock.bind(("0.0.0.0", TLS_PORT))
    sock.listen(5)

    print(f"[tls] control channel on {TLS_PORT}")

    while True:
        conn, addr = sock.accept()

        try:
            tls_conn = context.wrap_socket(conn, server_side=True)
        except ssl.SSLError:
            conn.close()
            continue

        try:
            msg = tls_conn.recv(1024).decode()
            print("[control]", addr, msg)
            tls_conn.send(b"authenticated")
        except Exception:
            pass

        tls_conn.close()


if __name__ == "__main__":
    threading.Thread(target=udp_server, daemon=True).start()
    threading.Thread(target=stats_loop, daemon=True).start()
    tls_control()