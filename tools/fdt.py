#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import struct


def properties(path):
    data = path.read_bytes()
    header = struct.unpack_from('>10I', data)
    if header[0] != 0xd00dfeed or header[1] > len(data):
        raise ValueError('Invalid DTB header.')
    pos, strings = header[2:4]
    stack = []
    result = {}
    while True:
        token, = struct.unpack_from('>I', data, pos)
        pos += 4
        if token == 1:
            end = data.index(b'\0', pos)
            stack.append(data[pos:end].decode())
            pos = (end + 4) & ~3
        elif token == 2:
            stack.pop()
        elif token == 3:
            length, offset = struct.unpack_from('>2I', data, pos)
            pos += 8
            end = data.index(b'\0', strings + offset)
            name = data[strings + offset:end].decode()
            if pos + length > len(data):
                raise ValueError('Truncated DTB property.')
            result[('/' + '/'.join(stack[1:]), name)] = data[pos:pos + length]
            pos = (pos + length + 3) & ~3
        elif token == 9:
            return result
        elif token != 4:
            raise ValueError('Invalid DTB token.')
