"""Decode v2 BLE service data supplied as hex, or listen for Wi-Fi UDP."""
import argparse
import json
import socket
import struct


def decode(raw):
    version, battery, temp, power, lux = struct.unpack('<BBhHi', raw)
    if version != 2 or battery > 100:
        raise ValueError('Expected v2 service data')
    return dict(version=version, battery=battery, centiC=temp,
                mW=-1 if power == 65535 else power, lux=lux)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hex', help='10 bytes after the service UUID')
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
                    if isinstance(record, dict) and record.get('version') == 2:
                        print(peer[0], json.dumps(record), flush=True)
                except (ValueError, UnicodeError):
                    continue
