#!/usr/bin/python3
import pathlib
import sys

p = pathlib.Path(sys.argv[1]) / 'boot/armbianEnv.txt'
s = p.read_text().splitlines()
values = next((line.split('=', 1)[1].split() for line in s if line.startswith('user_overlays=')), [])
if 'h96-gpu-1200' not in values:
    values.append('h96-gpu-1200')
s = [line for line in s if not line.startswith('user_overlays=')]
s.append('user_overlays=' + ' '.join(values))
p.write_text('\n'.join(s) + '\n')
