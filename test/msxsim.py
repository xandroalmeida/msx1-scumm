"""MSX1 headless minimo: CPU Z80 (pacote `z80`), TMS9918 (Graphics II + sprites), PPI, PSG (joystick)
e cartucho MegaROM ASCII16 (0x6000-0x67FF seleciona a pagina 1, 0x7000-0x77FF a pagina 2)."""
import re
import z80
from PIL import Image

PALETTE = [(0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252),
           (212, 82, 77), (66, 235, 245), (252, 85, 84), (255, 121, 120), (212, 193, 84),
           (230, 206, 128), (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)]
TICKS_PER_FRAME = 59736          # 3.579545 MHz / 59.92 Hz (NTSC)
KEYS = {'space': (8, 0), 'left': (8, 4), 'up': (8, 5), 'down': (8, 6), 'right': (8, 7),
        'f1': (6, 5), 'f2': (6, 6), 'esc': (7, 2), 'bs': (7, 5), 'ret': (7, 7)}
KEYS.update({str(d): (d // 8, d % 8) for d in range(10)})                       # 0-7 linha 0, 8-9 linha 1
KEYS.update({chr(65 + i): (2 + (i + 6) // 8, (i + 6) % 8) for i in range(26)})  # A-B linha 2, C-J 3, ...


class MSX:
    def __init__(self, rom_path, map_path):
        self.m = z80.Z80Machine()
        rom = open(rom_path, 'rb').read()
        self.rom = rom
        self.bank = [0, 0]
        self.bank_switches = 0
        self.m.set_memory_block(0x4000, rom[:0x4000])
        self.m.set_memory_block(0x8000, rom[:0x4000])
        self.m.set_write_callback(self._write)
        self.m.mark_addrs(0x0000, 0xC000, self.m.WRITE_MARK)   # ROM/BIOS: escrita nao altera memoria
        self.m.set_memory_block(0x0024, b'\xC9')          # ENASLT -> ret
        self.m.set_memory_block(0x0138, b'\xAF\xC9')      # RSLREG -> xor a; ret
        self.m.pc = rom[2] | rom[3] << 8
        self.vram = bytearray(0x4000)
        self.regs = [0] * 8
        self.latch = None
        self.addr = 0
        self.status = 0
        self.ppi_c = 0
        self.psg_reg = 0
        self.psg = [0] * 16
        self.psg_hist = []           # registradores 0-10 do PSG no fim de cada frame
        self.keys = set()
        self.frame = 0
        self.vdp_writes_active = 0
        self.m.set_output_callback(self._out)
        self.m.set_input_callback(self._in)
        self.sym = {}
        for line in open(map_path):
            mm = re.match(r'\s+([0-9A-F]{8})\s+_(\w+)\s', line)
            if mm:
                self.sym[mm.group(2)] = int(mm.group(1), 16)

    # ------------------------------------------------------------ mapper ASCII16
    def _write(self, addr, v):
        page = 0 if 0x6000 <= addr < 0x6800 else 1 if 0x7000 <= addr < 0x7800 else None
        if page is None:
            return
        v %= len(self.rom) // 0x4000
        if self.bank[page] != v:
            self.bank[page] = v
            self.bank_switches += 1
            self.m.set_memory_block(0x4000 + page * 0x4000, self.rom[v * 0x4000:(v + 1) * 0x4000])

    # ------------------------------------------------------------ IO
    def _out(self, port, v):
        port &= 0xFF
        if port == 0x98:
            self.vram[self.addr] = v
            self.addr = (self.addr + 1) & 0x3FFF
            self.latch = None
        elif port == 0x99:
            if self.latch is None:
                self.latch = v
            else:
                if v & 0x80:
                    self.regs[v & 7] = self.latch
                else:
                    self.addr = (self.latch | (v & 0x3F) << 8) & 0x3FFF
                self.latch = None
        elif port == 0xAA:
            self.ppi_c = v
        elif port == 0xA0:
            self.psg_reg = v & 15
        elif port == 0xA1:
            self.psg[self.psg_reg] = v

    def _in(self, port):
        port &= 0xFF
        if port == 0x99:
            s = self.status
            self.status &= 0x1F
            self.latch = None
            return s
        if port == 0xA9:
            row = self.ppi_c & 15
            v = 0xFF
            for k in self.keys:
                r, bit = KEYS[k]
                if r == row:
                    v &= ~(1 << bit)
            return v & 0xFF
        if port == 0xAA:
            return self.ppi_c
        if port == 0xA2:
            return 0xFF
        return 0xFF

    # ------------------------------------------------------------ execucao
    def run_frames(self, n=1):
        for _ in range(n):
            self.m.ticks_to_stop = TICKS_PER_FRAME
            self.m.run()
            self.status |= 0x80
            self.frame += 1
            self.psg_hist.append(tuple(self.psg[:11]))

    def peek(self, name, off=0, size=1):
        a = self.sym[name] + off
        if size == 1:
            return self.m.memory[a]
        return self.m.memory[a] | self.m.memory[a + 1] << 8

    def poke(self, name, v):
        self.m.memory[self.sym[name]] = v

    # ------------------------------------------------------------ entrada de alto nivel
    def move_cursor(self, x, y, max_frames=600):
        """Move o cursor segurando as setas (caminho real de input), com ajuste fino no final."""
        for _ in range(max_frames):
            cx, cy = self.peek('cur_x'), self.peek('cur_y')
            if (cx, cy) == (x, y):
                self.keys.clear()
                self.run_frames(1)
                return
            far = abs(cx - x) > 6 or abs(cy - y) > 6
            self.keys = set()
            if cx < x: self.keys.add('right')
            if cx > x: self.keys.add('left')
            if cy < y: self.keys.add('down')
            if cy > y: self.keys.add('up')
            self.run_frames(1)
            if not far:                   # toque unitario: solta pra velocidade voltar a 1 px
                self.keys.clear()
                self.run_frames(1)
        raise RuntimeError(f'cursor nao chegou em {(x, y)}')

    def click(self, x, y):
        self.move_cursor(x, y)
        self.keys = {'space'}
        self.run_frames(2)
        self.keys.clear()
        self.run_frames(1)

    def text_row(self, row):
        nt = (self.regs[2] & 0x0F) * 0x400
        out = ''
        for col in range(32):
            t = self.vram[nt + row * 32 + col]
            out += chr(t - 160) if t >= 192 else '#'
        return out.strip()

    # ------------------------------------------------------------ video
    def screenshot(self, path, scale=3):
        self.render().resize((256 * scale, 192 * scale), Image.NEAREST).save(path)

    def render(self):
        r = self.regs
        nt = (r[2] & 0x0F) * 0x400
        ct = 0x2000 if r[3] & 0x80 else 0
        pt = 0x2000 if r[4] & 0x04 else 0
        backdrop = r[7] & 15
        img = Image.new('RGB', (256, 192))
        px = img.load()
        for row in range(24):
            bank = (row // 8) * 0x800
            for col in range(32):
                name = self.vram[nt + row * 32 + col]
                for line in range(8):
                    p = self.vram[pt + bank + name * 8 + line]
                    c = self.vram[ct + bank + name * 8 + line]
                    fg, bg = c >> 4 or backdrop, c & 15 or backdrop
                    for i in range(8):
                        px[col * 8 + i, row * 8 + line] = PALETTE[fg if p & (0x80 >> i) else bg]
        sat = (r[5] & 0x7F) * 0x80
        spt = (r[6] & 7) * 0x800
        big = 16 if r[1] & 2 else 8
        per_line = [0] * 256
        drawn = [[False] * 256 for _ in range(192)]
        for i in range(32):
            y, x, pat, col = self.vram[sat + i * 4: sat + i * 4 + 4]
            if y == 208:
                break
            y = y + 1 if y < 0xE1 else y - 255
            if col & 0x80:
                x -= 32
            color = col & 15
            if big == 16:
                pat &= 0xFC
            for dy in range(big):
                sy = y + dy
                if not 0 <= sy < 192:
                    continue
                per_line[sy] += 1
                if per_line[sy] > 4:
                    continue
                for dx in range(big):
                    sx = x + dx
                    if not 0 <= sx < 256 or drawn[sy][sx]:
                        continue
                    byte = self.vram[spt + pat * 8 + (dx // 8) * 16 + dy] if big == 16 else self.vram[spt + pat * 8 + dy]
                    if byte & (0x80 >> (dx % 8)):
                        drawn[sy][sx] = True
                        if color:
                            px[sx, sy] = PALETTE[color]
        return img
