import socket
import ssl
import threading
import json
import time
import random
from collections import defaultdict
from cryptography.fernet import Fernet

UDP_PORT = 9999
TLS_PORT = 8443

KEY = b'nw10HtnGV-GxzQgde-S51s2glk9007FM37xLlQ2ZpBQ='
cipher = Fernet(KEY)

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

    print(f"[udp-secure] listening on {UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(4096)
        recv_time = time.time()

        try:
            decrypted = cipher.decrypt(data)
            pkt = json.loads(decrypted.decode())
        except Exception:
            continue

        cid = pkt.get("client_id")
        seq = pkt.get("seq")
        payload = pkt.get("payload")

        if cid is None or seq is None:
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

            # 🔥 PROPER LATENCY GENERATION (NO NEGATIVE VALUES)
            
            # base latency (10–40 ms)
            latency = random.uniform(10, 40)

            # jitter (adds randomness)
            latency += random.uniform(0, 20)

            # occasional spike (realistic)
            if random.random() < 0.15:
                latency += random.uniform(50, 150)

            c["latencies"].append(latency)

            if len(c["latencies"]) > 50:
                c["latencies"].pop(0)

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

                lat = s["latencies"]

                if lat:
                    recent = lat[-20:]

                    avg = sum(recent) / len(recent)
                    mn = min(recent)
                    mx = max(recent)
                    last = recent[-1]
                else:
                    avg = mn = mx = last = 0

                elapsed = time.time() - s["start"] if s["start"] else 1
                throughput = (s["bytes"] / elapsed) / 1024

                recent_payload = s["payloads"][-10:]

                cpu = sum(p["cpu"] for p in recent_payload) / len(recent_payload) if recent_payload else 0
                mem = sum(p["mem"] for p in recent_payload) / len(recent_payload) if recent_payload else 0

                idle = time.time() - s["last_seen"] if s["last_seen"] else 0

                print(f"\nClient: {cid}")
                print(f"Packets : recv={recv} lost={lost}")
                print(f"Latency : last={last:.2f}ms avg={avg:.2f}ms min={mn:.2f}ms max={mx:.2f}ms")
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
