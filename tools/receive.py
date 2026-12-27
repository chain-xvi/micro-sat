"""Decode v3 BLE service data supplied as hex, or listen for Wi-Fi UDP."""
import argparse
import json
import socket
import struct


def decode(raw):
    version, battery, temp, mv, light = struct.unpack('<BBhHB', raw)
    if version != 3 or battery > 100 or light > 100:
        raise ValueError('Expected v3 service data')
    return dict(version=version, battery=battery, centiC=temp,
                millivolts=mv, light=light)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hex', help='7 bytes after the service UUID')
    args = parser.parse_args()
    if args.hex:
        print(json.dumps(decode(bytes.fromhex(args.hex))))
    else:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(('', 4210))
            while True:
                data, peer = sock.recvfrom(1024)
                try:
                    record = json.loads(data)
                    if isinstance(record, dict) and record.get('version') == 3:
                        print(peer[0], json.dumps(record), flush=True)
                except (ValueError, UnicodeError):
                    continue
