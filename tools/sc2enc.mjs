// Ponte do build (tools/sfc.py) para o conversor Screen 2 (tools/screen2.mjs, do projeto msx1-image).
// Uso: node sc2enc.mjs METODO entrada.rgba saida.vram [entrada2.rgba saida2.vram ...]
// entrada = 256x192 RGBA cru; saida = 14336 bytes de VRAM (padroes 0x0000, nomes 0x1800, cores 0x2000).
import {encode} from './screen2.mjs';
import {readFileSync, writeFileSync} from 'node:fs';

const [method, ...files] = process.argv.slice(2);
for (let i = 0; i < files.length; i += 2) {
  const rgba = new Uint8Array(readFileSync(files[i]));
  writeFileSync(files[i + 1], encode(rgba, method).subarray(7));
}
