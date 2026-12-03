#!/usr/bin/env python3
"""Monta a MegaROM ASCII16: banco 0 = engine (do .ihx, 0x4000-0x7FFF) + bancos de dados do sfc."""
import glob
import os
import sys

BANK = 0x4000


def main(ihx, builddir, out, size_kb=128):
    rom = bytearray([0xFF] * BANK)
    top = 0
    for line in open(ihx):
        line = line.strip()
        if not line.startswith(':') or int(line[7:9], 16) != 0:
            continue
        n, addr = int(line[1:3], 16), int(line[3:7], 16)
        if addr < 0x4000 or addr + n > 0x8000:
            sys.exit(f'mkrom: codigo fora do banco 0 em {addr:04X} (engine passou de 16 KB?)')
        rom[addr - 0x4000:addr - 0x4000 + n] = bytes.fromhex(line[9:9 + 2 * n])
        top = max(top, addr + n)
    banks = sorted(glob.glob(os.path.join(builddir, 'bank*.bin')))
    for b in banks:
        rom += open(b, 'rb').read()
    total = int(size_kb) * 1024
    while len(rom) > total and total < 512 * 1024:
        total *= 2                       # MegaROM ASCII16: 128, 256 ou 512 KB
    size_kb = total // 1024
    if len(rom) > total:
        sys.exit('mkrom: dados nao cabem na MegaROM')
    rom += bytes([0xFF] * (total - len(rom)))
    open(out, 'wb').write(rom)
    print(f'ROM: {out} {size_kb} KB ASCII16 | engine 0x4000-0x{top - 1:04X} ({top - 0x4000} de 16384 B) '
          f'| bancos de dados: {len(banks)}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
