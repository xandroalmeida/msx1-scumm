// Copiado de ../msx1-image/web/screen2.mjs (mesmo autor): conversor de imagens reais para Screen 2.
// MSX1 Screen 2 encoder and decoder. The exported preview is decoded from SC2.
export const width = 256;
export const height = 192;
export const vramSize = 0x3800;
export const header = Uint8Array.of(0xFE, 0, 0, 0xFF, 0x37, 0, 0);
export const palette = [
  0x000000, 0x000000, 0x21C842, 0x5EDC78, 0x5455ED, 0x7D76FC, 0xD4524D, 0x42EBF5,
  0xFC5554, 0xFF7978, 0xD4C154, 0xE6CE80, 0x21B03B, 0xC95BBA, 0xCCCCCC, 0xFFFFFF,
];

export const methods = {
  spatial: 'Equilibra cores e contornos em fotos e imagens com texturas.',
  detail: 'Realça contornos e pixels individuais, sem dithering.',
  gradients: 'Suaviza transições de brilho com dithering.',
  closeTones: 'Prioriza matizes próximos aos da imagem original.',
};

const columns = width / 8;
const square = (value) => value * value;
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
const distance = (a, b) => square(a[0] - b[0]) + square(a[1] - b[1]) + square(a[2] - b[2]);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const subtract = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const scale = (a, value) => [a[0] * value, a[1] * value, a[2] * value];
const linearize = (c) => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
const linear = Array.from({length: 256}, (_, c) => linearize(c / 255));

function oklab(r, g, b) {
  const l = Math.cbrt(0.41222147 * r + 0.53633254 * g + 0.05144599 * b);
  const m = Math.cbrt(0.21190350 * r + 0.68069955 * g + 0.10739696 * b);
  const s = Math.cbrt(0.08830246 * r + 0.28171884 * g + 0.62997870 * b);
  return [
    0.21045426 * l + 0.79361779 * m - 0.00407205 * s,
    1.97799850 * l - 2.42859221 * m + 0.45059371 * s,
    0.02590404 * l + 0.78277177 * m - 0.80867577 * s,
  ];
}

const perceptual = (rgb) => oklab(...rgb.map(linearize));
function tone(r, g, b) {
  const luma = 0.299 * r + 0.587 * g + 0.114 * b;
  return [luma, 0.72 * (b - luma), 0.85 * (r - luma)];
}

const rgb = palette.map((c) => [c >> 16, (c >> 8) & 255, c & 255].map((value) => value / 255));
const paletteLab = rgb.map(perceptual);
const paletteTone = rgb.map((color) => tone(...color));
const chromaLength = paletteLab.map(([, a, b]) => Math.hypot(a, b));
const pairs = [];
for (let low = 1; low < 15; low++) {
  for (let high = low + 1; high <= 15; high++) {
    pairs.push({
      low, high, colors: high << 4 | low,
      mixTone: scale(add(paletteTone[low], paletteTone[high]), 0.5),
      mixes: Array.from({length: 9}, (_, count) =>
        perceptual(add(rgb[low], scale(subtract(rgb[high], rgb[low]), count / 8)))),
      contrast: distance(paletteLab[low], paletteLab[high]),
      chromaContrast: square(paletteLab[low][1] - paletteLab[high][1]) +
        square(paletteLab[low][2] - paletteLab[high][2]),
    });
  }
}
const neutralPairs = pairs.filter(({low, high}) => [1, 14, 15].includes(low) && [14, 15].includes(high));
const ranks = [
  [0, 4, 2, 6, 1, 5, 3, 7], [4, 0, 6, 2, 5, 1, 7, 3],
  [2, 6, 0, 4, 3, 7, 1, 5], [6, 2, 4, 0, 7, 3, 5, 1],
  [1, 5, 3, 7, 0, 4, 2, 6], [5, 1, 7, 3, 4, 0, 6, 2],
  [3, 7, 1, 5, 2, 6, 0, 4], [7, 3, 5, 1, 6, 2, 4, 0],
];

function phase(x, y) {
  const hash = Math.imul(x, 0x9E3779B9) ^ Math.imul(y >> 1, 0x85EBCA6B);
  const rotation = ((hash ^ (hash >>> 13)) & 3) * 2;
  return ranks[y & 7].map((_, i, row) => row[(i + rotation) & 7] / 7);
}

function write(vram, tile, y, colors, mask) {
  const address = ((y >> 3) * columns + tile) * 8 + (y & 7);
  vram[address] = mask;
  vram[0x2000 + address] = colors;
}

function detailSegment(errors) {
  let cost = Infinity;
  let colors = 0;
  let mask = 0;
  for (const pair of pairs) {
    const low = errors[pair.low], high = errors[pair.high];
    let sum = 0;
    for (let x = 0; x < 8; x++) sum += Math.min(low[x], high[x]);
    if (sum >= cost) continue;
    cost = sum;
    colors = pair.colors;
    mask = 0;
    for (let x = 0; x < 8; x++) if (high[x] < low[x]) mask |= 0x80 >> x;
  }
  return {cost, colors, mask};
}

function pixelErrors() {
  return Array.from({length: 16}, () => new Float64Array(8));
}

function spatialSegment(errors, horizontal, vertical, choices) {
  let best = Infinity;
  let colors = 0;
  let mask = 0;
  for (const pair of choices) {
    const lo = pair.low, hi = pair.high;
    const lowTone = paletteTone[lo], highTone = paletteTone[hi];
    const low = errors[lo], high = errors[hi];
    let costLow = low[0] + vertical[0].weight * distance(lowTone, vertical[0].tone)
      + horizontal[0].weight * distance(lowTone, horizontal[0].tone);
    let costHigh = high[0] + vertical[0].weight * distance(highTone, vertical[0].tone)
      + horizontal[0].weight * distance(highTone, horizontal[0].tone);
    let maskLow = 0, maskHigh = 0x80;
    // Two-state dynamic program. Each transition scores the average of its two pixels.
    for (let x = 1; x < 8; x++) {
      const target = horizontal[x], local = vertical[x];
      const mixed = target.weight * distance(pair.mixTone, target.tone);
      const lowLow = costLow + target.weight * distance(lowTone, target.tone);
      const highLow = costHigh + mixed;
      const lowHigh = costLow + mixed;
      const highHigh = costHigh + target.weight * distance(highTone, target.tone);
      const nextLow = lowLow <= highLow ? maskLow : maskHigh;
      maskHigh = (lowHigh <= highHigh ? maskLow : maskHigh) | (0x80 >> x);
      maskLow = nextLow;
      costLow = Math.min(lowLow, highLow) + low[x] + local.weight * distance(lowTone, local.tone);
      costHigh = Math.min(lowHigh, highHigh) + high[x] + local.weight * distance(highTone, local.tone);
    }
    costLow += horizontal[8].weight * distance(lowTone, horizontal[8].tone);
    costHigh += horizontal[8].weight * distance(highTone, horizontal[8].tone);
    const cost = Math.min(costLow, costHigh);
    if (cost < best) {
      best = cost;
      colors = pair.colors;
      mask = costLow <= costHigh ? maskLow : maskHigh;
    }
  }
  return {colors, mask};
}

function encodeSpatial(rgba, labs, vram) {
  const count = width * height;
  const tones = Array.from({length: count}, (_, i) =>
    tone(rgba[i * 4] / 255, rgba[i * 4 + 1] / 255, rgba[i * 4 + 2] / 255));
  const rendered = new Array(count);
  const strips = new Array(count / 8);

  function save(segment, tile, y, start) {
    write(vram, tile, y, segment.colors, segment.mask);
    const low = paletteTone[segment.colors & 15], high = paletteTone[segment.colors >> 4];
    for (let x = 0; x < 8; x++) rendered[start + x] = segment.mask & (0x80 >> x) ? high : low;
  }

  for (let y = 0; y < height; y++) {
    for (let tile = 0; tile < columns; tile++) {
      const index = y * columns + tile, start = index * 8;
      const errors = pixelErrors();
      let maxChroma = 0;
      for (let x = 0; x < 8; x++) {
        const at = start + x;
        const pixel = labs[at], chroma = Math.hypot(pixel[1], pixel[2]);
        maxChroma = Math.max(maxChroma, chroma);
        const left = Math.max(y * width, at - 1), right = Math.min((y + 1) * width - 1, at + 1);
        const edge = Math.max(distance(pixel, labs[left]), distance(pixel, labs[right]));
        const weight = 0.18 + 0.48 * edge / (edge + 0.025);
        const chromaWeight = 1.4 + 3 / (1 + 35 * chroma);
        for (let color = 1; color <= 15; color++) {
          const [l, a, b] = paletteLab[color];
          errors[color][x] = weight * (square(pixel[0] - l)
            + chromaWeight * (square(pixel[1] - a) + square(pixel[2] - b)));
        }
      }
      const seed = detailSegment(errors);
      if (seed.cost > 0) strips[index] = {errors, choices: maxChroma < 0.016 ? neutralPairs : pairs};
      save(seed, tile, y, start);
    }
  }

  const empty = {tone: [0, 0, 0], weight: 0};
  function boundary(local, index, neighbor) {
    return {
      tone: add(local.tone, subtract(tones[neighbor], rendered[neighbor])),
      weight: (0.85 / 4) / (1 + 28 * distance(labs[index], labs[neighbor])),
    };
  }
  const vertical = new Array(8), horizontal = new Array(9);
  for (let pass = 0; pass < 4; pass++) {
    const forward = pass % 2 === 0;
    for (let row = 0; row < height; row++) {
      const y = forward ? row : height - 1 - row;
      const above = y === 0 ? width : -width, below = y === height - 1 ? -width : width;
      for (let column = 0; column < columns; column++) {
        const tile = forward ? column : columns - 1 - column;
        const index = y * columns + tile, strip = strips[index], start = index * 8;
        if (!strip) continue;
        const pattern = phase(tile, y);
        for (let x = 0; x < 8; x++) {
          const at = start + x;
          const upper = subtract(tones[at + above], rendered[at + above]);
          const lower = subtract(tones[at + below], rendered[at + below]);
          const edge = Math.max(distance(labs[at], labs[at + above]), distance(labs[at], labs[at + below]));
          const target = add(tones[at], scale(add(upper, lower), 0.36));
          target[0] += 0.075 * (0.5 - pattern[x]);
          vertical[x] = {tone: target, weight: 0.22 / (1 + 18 * edge)};
          if (x > 0) horizontal[x] = {
            tone: scale(add(vertical[x - 1].tone, target), 0.5),
            weight: 0.85 / (1 + 28 * distance(labs[at - 1], labs[at])),
          };
        }
        horizontal[0] = tile === 0 ? empty : boundary(vertical[0], start, start - 1);
        horizontal[8] = tile === columns - 1 ? empty : boundary(vertical[7], start + 7, start + 8);
        save(spatialSegment(strip.errors, horizontal, vertical, strip.choices), tile, y, start);
      }
    }
  }
}

const warmWeight = (a, b) => clamp(Math.min(a, b) * 40, 0, 1);

function huePenalty([l, a, b], length) {
  let brightness = 1;
  for (let color = 1; color <= 15; color++) {
    const [targetL, targetA, targetB] = paletteLab[color];
    if (chromaLength[color] > 0.015 &&
        a * targetA + b * targetB > 0.90 * length * chromaLength[color]) {
      brightness = Math.min(brightness, Math.abs(l - targetL));
    }
  }
  return 9 + 128 / (1 + 5200 * square(brightness));
}

function gradientSegment(errors, target, pattern, variance, chromaWeight, neutral, closeTones, order, deltas) {
  const smoothness = 1 / (1 + 22 * variance);
  const pixelWeight = 0.19 + (1 - smoothness) * 0.52;
  const meanWeight = 25 * smoothness + 8;
  const meanChroma = closeTones ? 0.5 : chromaWeight;
  const muted = clamp((0.16 - Math.hypot(target[1], target[2])) * 12, 0, 1);
  const redPenalty = closeTones ? 0 : 6 * smoothness * warmWeight(target[1], target[2]) * muted;
  let best = Infinity, segment;
  for (const pair of neutral ? neutralPairs : pairs) {
    const low = errors[pair.low], high = errors[pair.high];
    let lowerBound = 0;
    for (let x = 0; x < 8; x++) lowerBound += Math.min(low[x], high[x]);
    if (lowerBound * pixelWeight >= best) continue;

    const phaseWeight = (closeTones ? 0.24 : 0.35) * smoothness * pair.contrast;
    const texture = pair.contrast + (closeTones ? 0 : 5 * pair.chromaContrast);
    const textureWeight = 3.4 * smoothness * smoothness * texture / 16;
    let pixelCost = 0;
    for (let x = 0; x < 8; x++) {
      pixelCost += low[x] * pixelWeight;
      deltas[x] = (high[x] - low[x]) * pixelWeight + pattern[x] * phaseWeight;
      let pos = x;
      while (pos > 0 && deltas[x] < deltas[order[pos - 1]]) {
        order[pos] = order[pos - 1];
        pos--;
      }
      order[pos] = x;
    }

    let mask = 0;
    for (let count = 0; count <= 8; count++) {
      const mean = pair.mixes[count];
      const dl = mean[0] - target[0], da = mean[1] - target[1], db = mean[2] - target[2];
      const meanCost = square(dl) + meanChroma * (square(da) + square(db))
        + redPenalty * square(Math.max(0, da));
      const cost = pixelCost - count * (count - 1) / 14 * phaseWeight
        + textureWeight * count * (8 - count) + meanWeight * meanCost;
      if (cost < best) {
        best = cost;
        segment = {colors: pair.colors, mask, mean};
      }
      if (count < 8) {
        const x = order[count];
        pixelCost += deltas[x];
        mask |= 0x80 >> x;
      }
    }
  }
  return segment;
}

function encodeStrips(rgba, labs, method, vram) {
  const gradients = method === 'gradients', closeTones = method === 'closeTones';
  const dither = gradients || closeTones;
  const errors = pixelErrors(), order = new Uint8Array(8), deltas = new Float64Array(8);
  const newRow = () => Array.from({length: columns + 2}, () => [0, 0, 0]);
  let current = newRow(), next = newRow();
  function diffuse(row, index, residual, amount) {
    for (let channel = 0; channel < 3; channel++) row[index][channel] += residual[channel] * amount / 16;
  }

  for (let y = 0; y < height; y++) {
    const step = dither && y % 2 ? -1 : 1;
    for (let column = 0; column < columns; column++) {
      const tile = step === 1 ? column : columns - 1 - column;
      const start = y * width + tile * 8;
      let mean = [0, 0, 0], sum = [0, 0, 0], maxChroma = 0;
      if (dither) {
        for (let x = 0; x < 8; x++) {
          const pixel = labs[start + x], offset = (start + x) * 4;
          for (let c = 0; c < 3; c++) {
            mean[c] += pixel[c] / 8;
            sum[c] += rgba[offset + c] / (255 * 8);
          }
          maxChroma = Math.max(maxChroma, square(pixel[1]) + square(pixel[2]));
        }
      }
      const threshold = 0.016 + (gradients ? clamp((0.52 - mean[0]) * 0.12, 0, 0.022) : 0);
      const neutral = maxChroma < square(threshold);
      const chromaWeight = dither ? 1.4 + 11 / (1 + 110 * Math.hypot(mean[1], mean[2])) : 1;
      let variance = 0;
      for (let x = 0; x < 8; x++) {
        const pixel = labs[start + x], [l, a, b] = pixel;
        if (dither) variance += distance(pixel, mean);
        const length = Math.hypot(a, b);
        const detailChroma = dither ? 0 : 4 * Math.max(0, 1 - 13 * length) * clamp((l - 0.38) * 4, 0, 1);
        const hueWeight = closeTones && !neutral ? huePenalty(pixel, length) : 0;
        const warm = gradients && !neutral ? warmWeight(a, b) : 0;
        for (let color = 1; color <= 15; color++) {
          const [pl, pa, pb] = paletteLab[color], chroma = chromaLength[color];
          let cost = square(l - pl) + (chromaWeight + detailChroma) * (square(a - pa) + square(b - pb));
          const alignment = a * pa + b * pb;
          if (hueWeight > 0) cost += hueWeight * Math.max(0, 0.82 * length * chroma - alignment);
          if (gradients && !neutral) {
            const hueError = (0.85 - 0.32 * warm) * chroma - alignment / Math.max(length, 0.035);
            cost += 3.6 * Math.max(0, hueError) * chroma
              + (pa < -0.03 ? 2.2 * warm : 0) + 4 * warm * square(Math.max(0, chroma - length));
          }
          errors[color][x] = cost;
        }
      }
      let segment;
      if (dither) {
        const solid = variance < 0.0001 && errors.findIndex((row, color) =>
          color > 0 && row.reduce((total, cost) => total + cost, 0) < 0.00015);
        if (solid > 0) {
          segment = {colors: solid << 4 | solid, mask: 0};
        } else {
          mean = perceptual(sum);
          if (gradients) mean[0] -= Math.min(0.25 * mean[0], Math.max(0, (0.38 - mean[0]) * 0.34));
          const index = tile + 1, carry = current[index];
          const target = [
            clamp(mean[0] + carry[0], 0, 1),
            clamp(mean[1] + (neutral ? 0 : carry[1]), -0.40, 0.40),
            clamp(mean[2] + (neutral ? 0 : carry[2]), -0.40, 0.40),
          ];
          segment = gradientSegment(errors, target, phase(tile, y), variance,
            chromaWeight, neutral, closeTones, order, deltas);
          const chromaLimit = neutral || closeTones ? 0 : Math.min(0.008, mean[0] * 0.025);
          const limit = [closeTones ? 0.038 : 0.055, chromaLimit, chromaLimit];
          const residual = target.map((value, c) => clamp(value - segment.mean[c], -limit[c], limit[c]));
          diffuse(current, index + step, residual, 6);
          diffuse(next, index - step, residual, 2);
          diffuse(next, index, residual, 5);
          diffuse(next, index + step, residual, 2);
        }
      } else {
        segment = detailSegment(errors);
      }
      write(vram, tile, y, segment.colors, segment.mask);
    }
    if (dither) {
      [current, next] = [next, current];
      for (const residual of next) residual.fill(0);
    }
  }
}

export function encode(rgba, method) {
  if (rgba.length !== width * height * 4 || !Object.hasOwn(methods, method)) {
    throw new Error('Parâmetros de conversão inválidos.');
  }
  const file = new Uint8Array(header.length + vramSize);
  file.set(header);
  const vram = file.subarray(header.length);
  for (let tile = 0; tile < 768; tile++) vram[0x1800 + tile] = tile & 255;
  vram[0x1B00] = 0xD0;
  const labs = Array.from({length: width * height}, (_, i) =>
    oklab(linear[rgba[i * 4]], linear[rgba[i * 4 + 1]], linear[rgba[i * 4 + 2]]));
  if (method === 'spatial') encodeSpatial(rgba, labs, vram);
  else encodeStrips(rgba, labs, method, vram);
  return file;
}

export function render(file) {
  if (file.length !== header.length + vramSize || !header.every((byte, i) => file[i] === byte)) {
    throw new Error('Arquivo SC2 inválido.');
  }
  const vram = file.subarray(header.length), output = new Uint8ClampedArray(width * height * 4);
  let offset = 0;
  for (let y = 0; y < height; y++) {
    for (let tile = 0; tile < columns; tile++) {
      const name = vram[0x1800 + (y >> 3) * columns + tile];
      const address = (y >> 6) * 0x800 + name * 8 + (y & 7);
      const pattern = vram[address], colors = vram[0x2000 + address];
      for (let x = 0; x < 8; x++) {
        const rgb = palette[pattern & (0x80 >> x) ? colors >> 4 : colors & 15];
        output[offset++] = rgb >> 16;
        output[offset++] = (rgb >> 8) & 255;
        output[offset++] = rgb & 255;
        output[offset++] = 255;
      }
    }
  }
  return output;
}

export function analogPreview(pixels, composite) {
  const gain = composite ? [0.91, 1, 0.74] : [0.88, 1, 0.63];
  const scale = gain.length, wide = width * scale;
  const output = new Uint8ClampedArray(wide * height * scale * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const i = (y * width + x) * 4;
      const left = x > 0 ? i - 4 : i, right = x < width - 1 ? i + 4 : i;
      const delta = [0, 1, 2].map((c) => (pixels[left + c] + pixels[right + c]) * 0.5 - pixels[i + c]);
      const luma = delta[0] * 0.299 + delta[1] * 0.587 + delta[2] * 0.114;
      const color = delta.map((value, c) => pixels[i + c] + (composite ? 0.70 * value - 0.45 * luma : 0.12 * value));
      for (let row = 0; row < scale; row++) {
        for (let col = 0; col < scale; col++) {
          const p = ((y * scale + row) * wide + x * scale + col) * 4;
          for (let c = 0; c < 3; c++) output[p + c] = Math.round(color[c] * gain[row]);
          output[p + 3] = 255;
        }
      }
    }
  }
  return {pixels: output, width: wide, height: height * scale};
}
