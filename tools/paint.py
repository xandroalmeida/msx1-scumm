"""Pintura em alta resolucao para salas bitmap: o jogo descreve a cena em coordenadas da sala (256x128)
e a tela e pintada 4x maior em cor real (gradientes, luz, brilho, sombra). Depois a sala e reduzida e o
conversor do msx1-image (tools/screen2.mjs) faz a passagem para a paleta e o limite de 2 cores/8 px.

Cores: tuplas RGB 0-255 ou '#rrggbb'. Todas as operacoes aceitam alpha (0-1).
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 4                                  # escala interna


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return np.array(c[:3], dtype=np.float32) / 255.0


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(int(v) for v in np.clip((a + (b - a) * t) * 255, 0, 255))


class Canvas:
    def __init__(self, w=256, h=128):
        self.w, self.h = w, h
        self.a = np.zeros((h * S, w * S, 3), np.float32)
        yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32)
        self.X, self.Y = (xx + 0.5) / S, (yy + 0.5) / S      # coordenadas da sala em cada pixel

    @classmethod
    def from_image(cls, path, w=256, h=128):
        c = cls(w, h)
        c.a = np.asarray(Image.open(path).convert('RGB').resize((w * S, h * S), Image.LANCZOS),
                         np.float32) / 255.0
        return c

    def image(self):
        return Image.fromarray((np.clip(self.a, 0, 1) * 255 + 0.5).astype(np.uint8))

    # ------------------------------------------------------------ mascaras
    def _box(self, x, y, w, h):
        return (self.X >= x) & (self.X < x + w) & (self.Y >= y) & (self.Y < y + h)

    def _draw_mask(self, fn):
        m = Image.new('L', (self.w * S, self.h * S), 0)
        fn(ImageDraw.Draw(m))
        return np.asarray(m, np.float32) / 255.0

    def _apply(self, mask, color, alpha=1.0):
        if isinstance(mask, np.ndarray) and mask.dtype == bool:
            mask = mask.astype(np.float32)
        m = (mask * alpha)[..., None]
        col = color if isinstance(color, np.ndarray) and color.ndim == 3 else rgb(color)
        self.a = self.a * (1 - m) + col * m

    # ------------------------------------------------------------ formas
    def fill(self, color):
        self.a[:] = rgb(color)

    def rect(self, x, y, w, h, color, alpha=1.0):
        self._apply(self._box(x, y, w, h), color, alpha)

    def vgrad(self, x, y, w, h, top, bottom, alpha=1.0):
        t = np.clip((self.Y - y) / max(h, 1e-3), 0, 1)[..., None]
        col = rgb(top) + (rgb(bottom) - rgb(top)) * t
        self._apply(self._box(x, y, w, h), col, alpha)

    def hgrad(self, x, y, w, h, left, right, alpha=1.0):
        t = np.clip((self.X - x) / max(w, 1e-3), 0, 1)[..., None]
        col = rgb(left) + (rgb(right) - rgb(left)) * t
        self._apply(self._box(x, y, w, h), col, alpha)

    def poly(self, pts, color, alpha=1.0, grad=None):
        """grad=(cor_de_cima, cor_de_baixo) pinta o poligono com gradiente vertical."""
        m = self._draw_mask(lambda d: d.polygon([(px * S, py * S) for px, py in pts], fill=255))
        if grad:
            ys = [p[1] for p in pts]
            t = np.clip((self.Y - min(ys)) / max(max(ys) - min(ys), 1e-3), 0, 1)[..., None]
            color = rgb(grad[0]) + (rgb(grad[1]) - rgb(grad[0])) * t
        self._apply(m, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        m = ((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2 <= 1
        self._apply(m, color, alpha)

    def line(self, x0, y0, x1, y1, color, width=1.0, alpha=1.0):
        m = self._draw_mask(lambda d: d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=255,
                                             width=max(1, int(width * S))))
        self._apply(m, color, alpha)

    def sphere(self, cx, cy, r, color, light=(-0.5, -0.6), alpha=1.0):
        """disco com sombreamento de esfera (luz vinda de 'light')."""
        dx, dy = (self.X - cx) / r, (self.Y - cy) / r
        d2 = dx * dx + dy * dy
        inside = d2 <= 1
        dz = np.sqrt(np.clip(1 - d2, 0, 1))
        lx, ly = light
        lz = np.sqrt(max(0.0, 1 - lx * lx - ly * ly))
        k = np.clip(dx * lx + dy * ly + dz * lz, 0, 1)
        col = rgb(color) * (0.25 + 0.75 * k)[..., None] + 0.35 * (k ** 12)[..., None]
        self._apply(inside, col, alpha)

    # ------------------------------------------------------------ volumes
    def panel(self, x, y, w, h, color, bevel=1.5, light=0.35, dark=0.45, alpha=1.0):
        """placa com chanfro: borda clara em cima/esquerda e escura embaixo/direita."""
        base = rgb(color)
        self.rect(x, y, w, h, color, alpha)
        hi = tuple(int(v) for v in np.clip(base + (1 - base) * light, 0, 1) * 255)
        lo = tuple(int(v) for v in base * (1 - dark) * 255)
        self.rect(x, y, w, bevel, hi, alpha)
        self.rect(x, y, bevel, h, hi, alpha)
        self.rect(x, y + h - bevel, w, bevel, lo, alpha)
        self.rect(x + w - bevel, y, bevel, h, lo, alpha)

    def cylinder(self, x, y, w, h, color, horizontal=False, alpha=1.0):
        """tubo/coluna com sombreamento cilindrico."""
        t = ((self.Y - y) / h) if horizontal else ((self.X - x) / w)
        k = np.clip(np.sin(np.clip(t, 0, 1) * np.pi), 0, 1)
        col = rgb(color) * (0.3 + 0.7 * k)[..., None] + 0.25 * (np.clip(1 - abs(t - 0.3) * 6, 0, 1))[..., None]
        self._apply(self._box(x, y, w, h), col, alpha)

    # ------------------------------------------------------------ luz
    def glow(self, cx, cy, r, color, strength=1.0):
        """luz aditiva com queda suave (lampadas, telas, brilho de cristal)."""
        d = np.sqrt((self.X - cx) ** 2 + (self.Y - cy) ** 2) / r
        k = np.clip(1 - d, 0, 1) ** 2 * strength
        self.a += rgb(color) * k[..., None]

    def cone(self, x, y, spread, length, color, strength=0.6):
        """facho de luz para baixo a partir de (x, y)."""
        dy = self.Y - y
        k = np.where(dy > 0, np.clip(1 - np.abs(self.X - x) / (1 + dy * spread), 0, 1), 0)
        k *= np.clip(1 - dy / length, 0, 1) * strength
        self.a += rgb(color) * k[..., None]

    def shade(self, x, y, w, h, amount=0.5, direction='down'):
        """escurece com gradiente (sombra de canto, piso que some ao fundo)."""
        t = {'down': (self.Y - y) / h, 'up': 1 - (self.Y - y) / h,
             'right': (self.X - x) / w, 'left': 1 - (self.X - x) / w}[direction]
        k = 1 - np.clip(t, 0, 1) * amount
        m = self._box(x, y, w, h)
        self.a = np.where(m[..., None], self.a * k[..., None], self.a)

    def vignette(self, amount=0.35):
        dx, dy = (self.X / self.w - 0.5) * 2, (self.Y / self.h - 0.5) * 2
        self.a *= (1 - amount * np.clip(dx * dx * 0.6 + dy * dy * 0.4, 0, 1))[..., None]

    def shadow(self, cx, cy, rx, ry, amount=0.5):
        """sombra eliptica no chao."""
        d = ((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2
        self.a *= (1 - amount * np.clip(1 - d, 0, 1))[..., None]

    def texture(self, amount=0.04, size=3.0, seed=1):
        """textura de baixa frequencia (metal escovado, rocha); evite ruido fino."""
        rng = np.random.default_rng(seed)
        n = rng.standard_normal((int(self.h * S / size) + 2, int(self.w * S / size) + 2)).astype(np.float32)
        img = Image.fromarray(((n * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8))
        img = img.resize((self.w * S, self.h * S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(S))
        k = (np.asarray(img, np.float32) / 255 - 0.5) * 2 * amount
        self.a += k[..., None]

    def paste_from(self, path, x, y, w, h):
        """copia o retangulo (coordenadas da sala) de outra imagem da mesma sala (variacao de estado)."""
        src = Canvas.from_image(path, self.w, self.h).a
        ys, xs = slice(int(y * S), int((y + h) * S)), slice(int(x * S), int((x + w) * S))
        self.a[ys, xs] = src[ys, xs]

    def blur(self, radius=1.0):
        img = self.image().filter(ImageFilter.GaussianBlur(radius * S))
        self.a = np.asarray(img, np.float32) / 255.0
