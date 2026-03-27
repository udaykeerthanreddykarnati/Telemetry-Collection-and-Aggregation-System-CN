import subprocess
import threading
import argparse


def start_client(server, cid):
    subprocess.run([
        "python3",
        "client.py",
        "--server",
        server,
        "--id",
        cid
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", required=True)
    parser.add_argument("--clients", type=int, default=5)

    args = parser.parse_args()

    threads = []

    for i in range(args.clients):
        cid = f"load_client_{i}"

        t = threading.Thread(target=start_client, args=(args.server, cid))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()