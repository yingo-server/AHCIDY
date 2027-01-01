#!/usr/bin/env python3
"""模拟一次真实客户端连接，验证服务端确实能接受连接。

做两件事：
  1. Server List Ping（握手 + 状态查询），拿到服务端版本与玩家数；
  2. 尝试一次离线登录（Login Start），读到 Login Success 即认为连接成功。

不做账号认证、不玩游戏，只验证"服务端在跑，并且愿意把连接放进来"。
"""
from __future__ import annotations

import json
import socket
import struct
import sys
import zlib

PROTOCOL = 767  # Minecraft 1.21.1
HOST = "127.0.0.1"
PORT = 25565
USERNAME = "ahcidy_ci_probe"
TIMEOUT = 30.0


def vi(value: int) -> bytes:
    out = bytearray()
    while True:
        b = value & 0x7F
        value >>= 7
        if value:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


class Conn:
    def __init__(self, host: str, port: int, timeout: float = TIMEOUT):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buf = bytearray()
        self.threshold = -1

    def send(self, payload: bytes) -> None:
        self.sock.sendall(vi(len(payload)) + payload)

    def _recv_exact(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("服务端关闭连接")
            self.buf += chunk
        data = bytes(self.buf[:n])
        del self.buf[:n]
        return data

    def _read_varint(self) -> int:
        value, shift = 0, 0
        while True:
            b = self._recv_exact(1)[0]
            value |= (b & 0x7F) << shift
            if not b & 0x80:
                return value
            shift += 7
            if shift > 35:
                raise ValueError("VarInt 过长")

    def read_packet(self) -> bytes:
        length = self._read_varint()
        body = self._recv_exact(length)
        if self.threshold >= 0:
            cursor = 0
            data_len, cursor = read_varint(body, cursor)
            body = body[cursor:]
            if data_len:
                body = zlib.decompress(body)
        return body

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def read_varint(data: bytes, pos: int = 0) -> tuple[int, int]:
    value, shift = 0, 0
    while True:
        b = data[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if not b & 0x80:
            return value, pos
        shift += 7


def read_string(data: bytes, pos: int) -> tuple[str, int]:
    size, pos = read_varint(data, pos)
    return data[pos:pos + size].decode("utf-8", "replace"), pos + size


def handshake(conn: Conn, next_state: int) -> None:
    payload = (
        vi(0x00)
        + vi(PROTOCOL)
        + vi(len(HOST.encode())) + HOST.encode()
        + struct.pack(">H", PORT)
        + vi(next_state)
    )
    conn.send(payload)


def server_state(conn: Conn, host: str, port: int) -> dict:
    handshake(conn, 1)
    conn.send(vi(0x00))                     # Status Request
    body = conn.read_packet()
    packet_id, pos = read_varint(body, 0)
    assert packet_id == 0x00, f"意外的包 id: {packet_id}"
    text, _ = read_string(body, pos)
    return json.loads(text)


def try_login(host: str, port: int, username: str) -> dict:
    conn = Conn(host, port)
    try:
        handshake(conn, 2)
        name = username.encode()
        conn.send(vi(0x00) + vi(len(name)) + name + b"\x00" * 16)  # Login Start
        for _ in range(20):
            body = conn.read_packet()
            packet_id, pos = read_varint(body, 0)
            if packet_id == 0x03:  # Set Compression
                conn.threshold, pos = read_varint(body, pos)
                continue
            if packet_id == 0x04:  # Login Plugin Request
                msg_id, pos = read_varint(body, pos)
                channel, pos = read_string(body, pos)
                conn.send(vi(0x02) + vi(msg_id))  # 不认识的通道，回"未理解"
                continue
            if packet_id == 0x00:  # Disconnect
                reason, _ = read_string(body, pos)
                return {"ok": False, "stage": "login", "reason": reason[:400]}
            if packet_id == 0x01:  # Encryption Request（仅正版验证模式）
                return {"ok": False, "stage": "login", "reason": "服务端在正版验证模式（encryption request）"}
            if packet_id == 0x02:  # Login Success
                pos += 16
                name_out, pos = read_string(body, pos)
                conn.send(vi(0x03))  # Login Acknowledged
                return {"ok": True, "stage": "play", "username": name_out}
        return {"ok": False, "stage": "login", "reason": "20 个包内没有结果"}
    finally:
        conn.close()


def main() -> int:
    global HOST, PORT
    if len(sys.argv) > 1:
        HOST = sys.argv[1]
    if len(sys.argv) > 2:
        PORT = int(sys.argv[2])
    print(f"探测 {HOST}:{PORT}")
    conn = Conn(HOST, PORT)
    try:
        state = server_state(conn, HOST, PORT)
    finally:
        conn.close()

    version = state.get("version", {})
    players = state.get("players", {})
    description = state.get("description", "")
    if isinstance(description, dict):
        description = description.get("text", "")
    print(f"  version  : {version.get('name')} (protocol {version.get('protocol')})")
    print(f"  players  : {players.get('online')}/{players.get('max')}")
    print(f"  motd     : {str(description)[:120]}")

    if version.get("protocol") != PROTOCOL:
        print(f"协议号不匹配：期望 {PROTOCOL}，实际 {version.get('protocol')}")
        return 1

    result = try_login(HOST, PORT, USERNAME)
    print(f"  login    : {json.dumps(result, ensure_ascii=False)}")
    if not result.get("ok"):
        return 1

    print("连接模拟成功：状态查询 + 离线登录均已通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
