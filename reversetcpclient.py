import socket
import struct
import random
import sys
from datetime import datetime

LOG_FILE = "run_log.txt"


def write_log(msg):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} {msg}\n")


def recv_exact(sock, length):
    data = b''

    while len(data) < length:

        packet = sock.recv(
            length - len(data)
        )

        if not packet:
            return None

        data += packet

    return data


def split_file(content, lmin, lmax, seed):

    random.seed(seed)

    chunks = []

    pos = 0

    while pos < len(content):

        remain = len(content) - pos

        if remain <= lmax:

            chunks.append(
                content[pos:]
            )

            break

        length = random.randint(
            lmin,
            lmax
        )

        chunks.append(
            content[pos:pos + length]
        )

        pos += length

    return chunks


def main():

    if len(sys.argv) != 7:

        print(
            "Usage:\n"
            "python3 reversetcpclient.py "
            "<serverIP> "
            "<serverPort> "
            "<filename> "
            "<Lmin> "
            "<Lmax> "
            "<seed>"
        )

        return

    HOST = sys.argv[1]

    PORT = int(sys.argv[2])

    INPUT_FILE = sys.argv[3]

    LMIN = int(sys.argv[4])

    LMAX = int(sys.argv[5])

    SEED = int(sys.argv[6])

    OUTPUT_FILE = "output.txt"

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        content = f.read()

    chunks = split_file(
        content,
        LMIN,
        LMAX,
        SEED
    )

    N = len(chunks)

    print(f"N = {N}")

    print("\nChunk Information:")

    start = 0

    for i, chunk in enumerate(chunks):

        print(
            f"Chunk {i+1}: "
            f"start={start}, "
            f"length={len(chunk)}"
        )

        start += len(chunk)

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    client.connect(
        (HOST, PORT)
    )

    # Initialization

    packet = struct.pack(
        "!HI",
        1,
        N
    )

    client.sendall(packet)

    write_log(
        f"SEND Initialization N={N}"
    )

    data = recv_exact(
        client,
        2
    )

    msg_type = struct.unpack(
        "!H",
        data
    )[0]

    if msg_type != 2:

        print("agree Error")

        client.close()

        return

    write_log("RECV agree")

    all_reverse = ""

    for i, chunk in enumerate(chunks):

        chunk_bytes = chunk.encode(
            "utf-8"
        )

        packet = struct.pack(
            "!HI",
            3,
            len(chunk_bytes)
        )

        client.sendall(packet)

        client.sendall(chunk_bytes)

        write_log(
            f"SEND reverseRequest block={i+1}"
        )

        header = recv_exact(
            client,
            6
        )

        msg_type, length = struct.unpack(
            "!HI",
            header
        )

        reverse_data = recv_exact(
            client,
            length
        ).decode("utf-8")

        write_log(
            f"RECV reverseAnswer block={i+1}"
        )

        print(
            f"Block {i+1}:"
        )

        print(reverse_data)

        all_reverse += reverse_data

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(all_reverse)

    client.close()

    print("\nFinished.")

    print(
        f"Output saved to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()