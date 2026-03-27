import socket
import ssl
import json
import time
import random
import argparse
import psutil

CONTROL_PORT = 8443
UDP_PORT = 9999


def tls_auth(server):
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    secure = context.wrap_socket(sock)

    secure.connect((server, CONTROL_PORT))
    secure.send(b"client authentication")

    reply = secure.recv(1024)
    print("[tls]", reply.decode())

    secure.close()


def udp_stream(server, cid):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    seq = 0

    print(f"[udp] sending REAL telemetry to {server}:{UDP_PORT}")

    while True:
        payload = {
            "cpu": psutil.cpu_percent(interval=None),
            "mem": psutil.virtual_memory().percent,
            "temp": random.uniform(35, 75)  # keep fake (mac usually blocks temp)
        }

        packet = json.dumps({
            "client_id": cid,
            "seq": seq,
            "ts": time.time(),
            "payload": payload
        }).encode()

        # simulate 10% packet loss
        if random.random() > 0.10:
            print(f"[udp] sent seq={seq} cpu={payload['cpu']:.1f}% mem={payload['mem']:.1f}%")
            sock.sendto(packet, (server, UDP_PORT))
        else:
            print(f"[udp] DROPPED seq={seq}")

        seq += 1
        time.sleep(0.5)  # slower so values visibly change


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", required=True)
    parser.add_argument("--id", default="client1")

    args = parser.parse_args()

    tls_auth(args.server)
    udp_stream(args.server, args.id)