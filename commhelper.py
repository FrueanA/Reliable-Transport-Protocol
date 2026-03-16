#!/usr/bin/env python3
import struct
import zlib

# identifiers
MAGIC = 0x52545031
VERSION = 1

# packet types
TYPE_DATA = 1
TYPE_ACK = 2
TYPE_FIN = 3

# network byte order (big endian)
HEADER_FMT = '!IBBBBIIIHHI'
HEADER_SIZE = struct.calcsize(HEADER_FMT)

MAX_DATAGRAM = 1400
MAX_PAYLOAD = MAX_DATAGRAM - HEADER_SIZE


# compute CRC32 over header + payload
def _checksum_bytes(header_without_checksum: bytes, payload: bytes) -> int:
    return zlib.crc32(header_without_checksum + payload) & 0xFFFFFFFF


def encode_packet(pkt_type: int, seq: int = 0, ack: int = 0, sack: int = 0, wnd: int = 0, payload: bytes = b'', flags: int = 0) -> bytes:
    # make sure payload fits in packet
    if len(payload) > MAX_PAYLOAD:
        raise ValueError(f'payload too large: {len(payload)} > {MAX_PAYLOAD}')

    # build header + make checksum 0 for calculation
    header_wo = struct.pack(
        HEADER_FMT,
        MAGIC,
        VERSION,
        pkt_type,
        flags,
        HEADER_SIZE,
        seq,
        ack,
        sack,
        wnd,
        len(payload),
        0,
    )

    # compute checksum over header + payload
    checksum = _checksum_bytes(header_wo[:-4] + b'\x00\x00\x00\x00', payload)

    # rebuild header with real checksum + payload
    return struct.pack(
        HEADER_FMT,
        MAGIC,
        VERSION,
        pkt_type,
        flags,
        HEADER_SIZE,
        seq,
        ack,
        sack,
        wnd,
        len(payload),
        checksum,
    ) + payload


def decode_packet(data: bytes):

    # packet must contain a header
    if len(data) < HEADER_SIZE:
        return None

    # unpack header
    try:
        magic, version, pkt_type, flags, hdr_len, seq, ack, sack, wnd, length, checksum = struct.unpack(
            HEADER_FMT, data[:HEADER_SIZE]
        )
    except struct.error:
        return None

    if magic != MAGIC or version != VERSION or hdr_len != HEADER_SIZE:
        return None

    # verify payload lengt
    if len(data) != HEADER_SIZE + length:
        return None

    payload = data[HEADER_SIZE:]

    # recompute checksum to cehck for corruption
    expected = _checksum_bytes(data[:HEADER_SIZE - 4] + b'\x00\x00\x00\x00', payload)
    if checksum != expected:
        return None

    # return packet info
    return {
        'type': pkt_type,
        'flags': flags,
        'seq': seq,
        'ack': ack,
        'sack': sack,
        'wnd': wnd,
        'length': length,
        'payload': payload,
    }