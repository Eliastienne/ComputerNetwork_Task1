import socket
import struct
import threading
from datetime import datetime

LOG_FILE = "run_log.txt"


def write_log(msg):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} {msg}\n")


def recv_exact(conn, length):
    data = b''

    while len(data) < length:
        packet = conn.recv(length - len(data))

        if not packet:
            return None

        data += packet

    return data


def handle_client(conn, addr):
    print(f"Connected: {addr}")

    try:

        # Initialization
        header = recv_exact(conn, 6)

        if not header:
            return

        msg_type, N = struct.unpack("!HI", header)

        write_log(f"RECV Initialization N={N}")

        if msg_type != 1:
            print("Initialization Error")
            return

        # agree
        agree_packet = struct.pack("!H", 2)

        conn.sendall(agree_packet)

        write_log("SEND agree")

        # reverseRequest循环
        for i in range(N):

            header = recv_exact(conn, 6)

            if not header:
                break

            msg_type, length = struct.unpack("!HI", header)

            if msg_type != 3:
                print("reverseRequest Error")
                break

            data = recv_exact(conn, length)

            if not data:
                break

            text = data.decode("utf-8")

            print(f"Block {i+1}: {text}")

            write_log(f"RECV reverseRequest block={i+1}")

            reverse_text = text[::-1]

            reverse_bytes = reverse_text.encode("utf-8")

            packet = struct.pack(
                "!HI",
                4,
                len(reverse_bytes)
            )

            conn.sendall(packet)

            conn.sendall(reverse_bytes)

            write_log(
                f"SEND reverseAnswer block={i+1}"
            )

    except Exception as e:
        print("Server Error:", e)

    finally:
        conn.close()
        print(f"Disconnected: {addr}")


def main():

    HOST = "0.0.0.0"
    PORT = 8888

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))

    server.listen()

    print(f"Server listening on {PORT}")

    while True:

        conn, addr = server.accept()

        threading.Thread(
            target=handle_client,
            args=(conn, addr),
            daemon=True
        ).start()


if __name__ == "__main__":
    main()