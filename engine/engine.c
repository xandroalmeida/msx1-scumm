/*
 * MSX1-SCUMM - engine v2 (estilo SCUMM) para MSX1, MegaROM ASCII16. Comum a todos os jogos em games/:
 * tudo que e do jogo (salas, objetos, atores, verbos, scripts, sons, textos da interface) vem do banco GLOBAL.
 *
 * Memoria: banco 0 (pagina 1, fixo) = este codigo. Pagina 2 (0x8000) = banco 1 (GLOBAL: cabecalho,
 * fonte, sprites, objetos, atores, verbos e TODOS os scripts) mapeado o tempo todo; os bancos de sala
 * so sao mapeados dentro de load_room/rebuild_map/blit_obj, que sempre devolvem o banco GLOBAL.
 *
 * Tela (32x24): 0-1 falas | 2-17 sala | 18 sentenca | 19-21 verbos | 22-23 inventario.
 */
#include <stdint.h>
#include <string.h>

__sfr __at 0x98 VDP_DATA;
__sfr __at 0x99 VDP_CTRL;
__sfr __at 0xA0 PSG_ADDR;
__sfr __at 0xA1 PSG_WR;
__sfr __at 0xA2 PSG_RD;
__sfr __at 0xA9 PPI_B;
__sfr __at 0xAA PPI_C;

#define MAPPER_P2 (*(volatile uint8_t *)0x7000)
#define GBANK 1
#define U8(a)  (*(const uint8_t *)(uint16_t)(a))
#define U16(a) (*(const uint16_t *)(uint16_t)(a))
#define PTR(a) ((const char *)(uint16_t)(a))

/* cabecalho do banco GLOBAL (0x8000) - ver tools/sfc.py */
#define HDR        0x8000
#define H_BOOT     (HDR + 0)
#define H_VERBS    (HDR + 2)
#define H_DEFAULTS (HDR + 4)
#define H_OBJECTS  (HDR + 6)
#define H_NOBJ     (HDR + 8)
#define H_ROOMS    (HDR + 9)
#define H_FONT     (HDR + 11)
#define H_SPRITES  (HDR + 13)
#define H_NSPR     (HDR + 15)
#define H_ACTORS   (HDR + 16)
#define H_NACT     (HDR + 18)
#define H_NVERBS   (HDR + 19)
#define H_COSTUMES (HDR + 20)
#define H_NARR     (HDR + 22)
#define H_UICOLOR  (HDR + 23)
#define H_SFX      (HDR + 24)
#define H_MUSIC    (HDR + 26)
#define H_NOTES    (HDR + 28)
#define H_SAVE     (HDR + 30)
#define H_NSAVE    (HDR + 32)
#define H_VROLES   (HDR + 33)   /* ids dos verbos com papel no engine: andar, usar, dar, trocar */
#define H_CURHOT   (HDR + 37)   /* ponto ativo da mira (x, y) dentro do sprite */
#define H_UI       (HDR + 39)   /* textos da interface (tabela de ponteiros, ver UI_*) */
#define H_TITLE    (HDR + 41)   /* sala da tela de abertura (0 = sem), musica dela, paginas de ajuda */
#define H_TMUSIC   (HDR + 42)
#define H_HELP     (HDR + 43)
#define ROOM_ENT   6            /* banco, ponteiro, spawn x (u16), spawn y */
enum { UI_PW_PROMPT, UI_PW_BAD, UI_PW_OK, UI_PW_LABEL, UI_WITH, UI_TO, UI_THANKS, UI_ALONE,
       UI_TITLE, UI_START, UI_HELP, UI_MENUKEYS, UI_HELPKEYS };
#define UI(i) PTR(U16(U16(H_UI) + ((i) << 1)))

#define OBJ_SIZE 20
#define OF_HIDDEN0 1
#define OF_DARKOK  2
#define OF_ACTOR   4
#define AF_PLAYABLE 1
#define AF_SLOW     2
#define OWN_ROOM 0
#define OWN_GONE 0xFF
#define NARRATOR 0xFE

#define MAXOBJ    128
#define MAXACT    6
#define MAXBOX    8
#define NTHREADS  8
#define ROOM_ROWS 16
#define ROW_MSG   0
#define ROW_ROOM  2
#define ROOM_Y    16
#define ROW_SENT  18
#define ROW_VERB  19
#define ROW_INV   22
#define TILE_SPACE 192
#define TILE_HLVERB 172          /* banco 2: letra destacada de cada verbo (172..182) */
#define TILE_HLNUM  185          /* banco 2: digitos 1..6 do inventario (186..191) */
#define HL_COLOR    0x1B          /* preto sobre amarelo claro: letra invertida */
#define CURSOR_PAT 63
#define MARKER_PAT 62            /* seta sobre o personagem selecionado */
#define NAMETBL 0x1800
#define SAT     0x1B00
#define SPRPAT  0x3800

#define V_WALK   U8(H_VROLES)
#define V_USE    U8(H_VROLES + 1)
#define V_GIVE   U8(H_VROLES + 2)
#define V_SWITCH U8(H_VROLES + 3)

enum {
    OP_END, OP_BREAK, OP_DELAY, OP_SAY, OP_WAITMSG, OP_WALK, OP_WAITWALK, OP_SETSTATE, OP_IFSTATENE,
    OP_PICKUP, OP_IFNOTOWNED, OP_DESTROY, OP_SETVAR, OP_IFVARNE, OP_JUMP, OP_CUTSCENE, OP_FACE,
    OP_START, OP_PUT, OP_INCVAR, OP_IFOWNED, OP_IFSTATEEQ, OP_IFVAREQ, OP_IFNOTEGO, OP_IFNOTNEAR,
    OP_LIGHTS, OP_IFNOTINROOM, OP_SETEGO, OP_STARTGLOBAL, OP_IFEGO, OP_IFINROOM, OP_IFNEAR, OP_GIVE,
    OP_SOUND, OP_MUSIC, OP_SAYB
};

#define SFX_PEGAR 1             /* efeitos tocados pelo proprio engine */
#define SFX_PORTA 2

#define W_NONE 0
#define W_MSG  1
#define W_WALK 2
#define TF_SENTENCE 1
#define TF_ROOM     2

typedef struct {
    uint16_t pc, delay;
    uint8_t active, wait, warg, flags;
} Thread;

typedef struct {
    uint16_t x, tx, fx;
    uint8_t y, ty, fy;
    uint8_t room, dir, frame, anim, walking, box, nbox, fbox;
    uint8_t cos, color, flags;
} Actor;

/* ---- estado (nao-static = inspecionado pelo harness de teste) ---- */
uint8_t  cur_x = 128, cur_y = 80;
uint8_t  cur_room, camx, room_lit, ego, cutscene;
uint8_t  obj_state[MAXOBJ + 1], obj_owner[MAXOBJ + 1];
uint8_t  vars[64];
uint16_t msg_timer, frame_count;
Actor    actors[MAXACT + 1];
uint8_t  sentence_busy, verb;

static uint8_t  nobj, nact, room_w, room_bank, nbox, need_redraw, cam_target, cam_moved;
static uint16_t room_map;
static uint8_t  room_bitmap;            /* sala bitmap: 512 tiles unicos (linha*32+coluna), sem rolagem */
static uint16_t room_pat, room_col;
static uint16_t bx1[MAXBOX], bx2[MAXBOX];
static uint8_t  by1[MAXBOX], by2[MAXBOX];
static uint8_t  nexthop[MAXBOX * MAXBOX];
static uint16_t gx[MAXBOX * MAXBOX];
static uint8_t  gy[MAXBOX * MAXBOX];
static uint8_t  roommap[64 * ROOM_ROWS];
static uint16_t objoff[MAXOBJ + 1];     /* offset de cada objeto na tabela global (cache) */
static uint8_t  robj[32], nrobj;        /* objetos que podem estar na sala atual (+ atores) */
static Thread   threads[NTHREADS];
static Thread  *cur_thread;
static uint8_t  obj1, obj2, with_wait, hover, pending;
static uint8_t  prev_in, hold;
static char     sbuf[48];
static char     msgtxt[80];            /* fala copiada do banco de textos */

static void map(uint8_t b) { MAPPER_P2 = b; }

/* ------------------------------------------------------------------ VDP */
static void vdp_reg(uint8_t r, uint8_t v) { VDP_CTRL = v; VDP_CTRL = 0x80 | r; }
static void vdp_waddr(uint16_t a) { VDP_CTRL = (uint8_t)a; VDP_CTRL = ((a >> 8) & 0x3F) | 0x40; }
static void vdp_write(uint16_t dst, const uint8_t *src, uint16_t n) { vdp_waddr(dst); while (n--) VDP_DATA = *src++; }
static void vdp_fill(uint16_t dst, uint8_t v, uint16_t n) { vdp_waddr(dst); while (n--) VDP_DATA = v; }
static void wait_vblank(void) { while (!(VDP_CTRL & 0x80)) ; }

/* 32 bytes p/ VRAM: outi + jp nz = 29 T/byte, o mais rapido seguro no TMS9918 em area ativa */
static void out_row32(const uint8_t *src) __naked
{
    (void)src;                  /* sdcccall(1): src em HL */
    __asm
        ld   c, #0x98
        ld   b, #32
    00001$:
        outi
        jp   nz, 00001$
        ret
    __endasm;
}

/* copia em rajada com a TELA DESLIGADA (TMS9918 sem limite de acesso): otir, 21 T/byte.
   sdcccall(1): src em HL, n em DE. O endereco de VRAM ja deve estar setado. */
static void vdp_otir(const uint8_t *src, uint16_t n) __naked
{
    (void)src; (void)n;
    __asm
        ld   c, #0x98
    00001$:
        ld   a, d
        or   a, a
        jr   z, 00002$
        ld   b, #0              ; 256 bytes
        otir
        dec  d
        jr   00001$
    00002$:
        ld   a, e
        or   a, a
        ret  z
        ld   b, e
        otir
        ret
    __endasm;
}

/* ------------------------------------------------------------------ som (PSG AY-3-8910)
   Canais A e B: musica (dois fluxos de nota,duracao). Canal C: efeitos (tom e/ou ruido), 1 passo/frame.
   R7: bit 7 = porta B saida e bit 6 = porta A entrada (joystick) - nunca mudar esses dois. */
static const uint8_t *sfx_p;
static uint16_t mus_start[2], mus_p[2];
static uint8_t  mus_left[2], mus_vol[2], mus_dec[2], mus_base[2], mus_id;

static void psg(uint8_t r, uint8_t v) { PSG_ADDR = r; PSG_WR = v; }

static void play_sfx(uint8_t id)
{
    sfx_p = (const uint8_t *)U16(U16(H_SFX) + ((uint16_t)id << 1));
}

static void play_music(uint8_t id)
{
    uint8_t c;
    mus_id = id;
    for (c = 0; c < 2; c++) {
        uint16_t p = id ? U16(U16(H_MUSIC) + ((uint16_t)(id - 1) << 2) + (c << 1)) : 0;
        mus_base[c] = c ? 10 : 12;
        if (p && U8(p) == 0xFD) { mus_base[c] = U8(p + 1); p += 2; }   /* volume proprio */
        mus_p[c] = p;
        mus_start[c] = p;
        mus_left[c] = 0;
        psg(8 + c, 0);
    }
}

static void sound_frame(void)
{
    uint8_t c, f, n;
    if (sfx_p) {
        f = *sfx_p;
        if (f == 0xFF) { sfx_p = 0; psg(10, 0); psg(7, 0xBC); }
        else {
            psg(4, sfx_p[1]); psg(5, sfx_p[2]); psg(6, sfx_p[3]);
            psg(7, 0x98 | ((f & 0x40) ? 0 : 0x04) | ((f & 0x80) ? 0 : 0x20));
            psg(10, f & 15);
            sfx_p += 4;
        }
    }
    for (c = 0; c < 2; c++) {
        uint16_t p = mus_p[c];
        if (!p) continue;
        if (!mus_left[c]) {
            n = U8(p);
            if (n == 0xFF) { p = mus_start[c]; n = U8(p); }
            if (n == 0xFE) { mus_p[c] = 0; psg(8 + c, 0); continue; }
            mus_left[c] = U8(p + 1);
            mus_p[c] = p + 2;
            if (n) {
                uint16_t per = U16(U16(H_NOTES) + ((uint16_t)n << 1));
                psg(c << 1, (uint8_t)per); psg((c << 1) + 1, per >> 8);
                mus_vol[c] = mus_base[c];
            } else mus_vol[c] = 0;
            mus_dec[c] = 0;
        }
        mus_left[c]--;
        if (mus_vol[c] && mus_vol[c] + 4 > mus_base[c] && ++mus_dec[c] >= 6) { mus_dec[c] = 0; mus_vol[c]--; }
        psg(8 + c, mus_left[c] ? mus_vol[c] : 0);       /* ultimo frame mudo: separa as notas */
    }
}

/* ------------------------------------------------------------------ texto */
static uint8_t glyph(char c) { return (c < 32 || c > 95) ? (uint8_t)('?' + 160) : (uint8_t)(c + 160); }
static void clear_row(uint8_t row) { vdp_fill(NAMETBL + ((uint16_t)row << 5), TILE_SPACE, 32); }

static void print_at(uint8_t row, uint8_t col, const char *s)
{
    vdp_waddr(NAMETBL + ((uint16_t)row << 5) + col);
    while (*s && *s != '|' && col < 32) { VDP_DATA = glyph(*s++); col++; }
}

/* imprime ate '|' ou fim, centralizado; devolve o inicio da proxima linha (ou 0) */
static const char *print_line(uint8_t row, const char *s)
{
    uint8_t n = 0;
    while (s[n] && s[n] != '|') n++;
    clear_row(row);
    print_at(row, (32 - (n > 32 ? 32 : n)) >> 1, s);
    return s[n] == '|' ? s + n + 1 : 0;
}

static char *cat(char *d, const char *s) { while (*s) *d++ = *s++; return d; }

static void show_msg(uint8_t who, const char *s)
{
    uint8_t color;
    uint16_t n = strlen(s);
    if (who == NARRATOR) color = U8(H_NARR);
    else color = actors[who ? who : ego].color;
    vdp_fill(0x2000 + TILE_SPACE * 8, (color << 4) | 1, 64 * 8);   /* cor da fonte no banco 0 */
    s = print_line(ROW_MSG, s);
    if (s) print_line(ROW_MSG + 1, s); else clear_row(ROW_MSG + 1);
    msg_timer = 50 + n * 3;
}

static void clear_msg(void) { clear_row(ROW_MSG); clear_row(ROW_MSG + 1); msg_timer = 0; }

/* ------------------------------------------------------------------ objetos */
#define obj_off(id) (objoff[(id)])
static const char *obj_name(uint8_t id) { return PTR(U16(obj_off(id) + 14)); }
static uint16_t cos_off(uint8_t c) { return U16(H_COSTUMES) + ((uint16_t)c << 3); }

static uint8_t static_in_room(uint8_t id)
{
    uint16_t o = obj_off(id);
    if (U8(o + 5) & OF_ACTOR) return 0;
    if (U8(o) != cur_room || obj_owner[id] != OWN_ROOM) return 0;
    if ((U8(o + 5) & OF_HIDDEN0) && obj_state[id] == 0) return 0;
    return 1;
}

static uint8_t obj_at(uint16_t rx, uint8_t ry)
{
    uint8_t i, id, found = 0, fl, cx = rx >> 3, cy = ry >> 3;
    for (i = 0; i < nrobj; i++) {
        uint16_t o;
        id = robj[i];
        o = obj_off(id);
        fl = U8(o + 5);
        if (!room_lit && !(fl & OF_DARKOK)) continue;
        if (fl & OF_ACTOR) {
            uint8_t ai = U8(o + 18), top;
            Actor *a = &actors[ai];
            if (a->room != cur_room || ai == ego) continue;
            top = a->y - (U8(cos_off(a->cos) + 1) == 2 ? 31 : 15);
            if (rx + 12 >= a->x && rx < a->x + 12 && ry + 4 >= top && ry <= a->y + 4) found = id;   /* folga: alvo que anda */
        } else if (static_in_room(id)) {
            if (cx >= U8(o + 1) && cx < U8(o + 1) + U8(o + 3) && cy >= U8(o + 2) && cy < U8(o + 2) + U8(o + 4))
                found = id;
        }
    }
    return found;
}

static uint8_t inv_at(uint8_t slot)
{
    uint8_t id;
    for (id = 1; id <= nobj; id++)
        if (obj_owner[id] == ego && !(U8(obj_off(id) + 5) & OF_ACTOR) && slot-- == 0) return id;
    return 0;
}

static void draw_inventory(void)
{
    static const uint8_t cols[3] = { 1, 11, 21 };
    uint8_t slot, id;
    clear_row(ROW_INV); clear_row(ROW_INV + 1);
    for (slot = 0; slot < 6; slot++) {
        id = inv_at(slot);
        if (!id) break;
        print_at(ROW_INV + (slot >= 3), cols[slot % 3], obj_name(id));
        vdp_waddr(NAMETBL + ((uint16_t)(ROW_INV + (slot >= 3)) << 5) + cols[slot % 3] - 1);
        VDP_DATA = TILE_HLNUM + 1 + slot;               /* tecla 1-6 */
    }
}

/* ------------------------------------------------------------------ sala */
/* Sala bitmap: o tile t = linha*32 + coluna (linhas 0-15 da sala = linhas 2-17 da tela) tem padrao proprio.
   Linhas 0-5 -> banco 0 da VRAM (tiles 0-191; 192-255 = fonte), 6-13 -> banco 1, 14-15 -> banco 2 (0-63). */
static uint16_t bm_addr(uint16_t t)
{
    if (t < 192) return t << 3;
    if (t < 448) return 0x800 + ((t - 192) << 3);
    return 0x1000 + ((t - 448) << 3);
}

/* copia celulas para a VRAM com a tela ligada (vdp_write em C e lento o bastante p/ o TMS9918).
   base: origem = padroes da sala (indice t); senao = imagem do objeto (celulas em ordem, w*h). */
static void bm_cells(uint8_t x, uint8_t y, uint8_t w, uint8_t h, uint16_t pat, uint16_t col, uint8_t base)
{
    uint8_t i, j;
    uint16_t t, a, s, k = 0;
    map(room_bank);
    for (j = 0; j < h; j++)
        for (i = 0; i < w; i++) {
            t = ((uint16_t)(y + j) << 5) + x + i;
            a = bm_addr(t);
            s = base ? t << 3 : k;
            k += 8;
            vdp_write(a, (const uint8_t *)(pat + s), 8);
            vdp_write(a + 0x2000, (const uint8_t *)(col + s), 8);
        }
    map(GBANK);
}

static uint8_t blit_obj(uint8_t id)
{
    uint16_t o = obj_off(id), img;
    uint8_t w, h, rw;
    uint8_t *dst;
    const uint8_t *src;
    img = U16(o + 10 + (obj_state[id] ? 2 : 0));
    if (!img) return 0;
    rw = room_w;                /* copia local: contorna bug do SDCC 4.6 com IY */
    w = U8(o + 3); h = U8(o + 4);
    if (room_bitmap) {
        bm_cells(U8(o + 1), U8(o + 2), w, h, img, img + ((uint16_t)w * h << 3), 0);
        return 1;
    }
    dst = roommap + (uint16_t)U8(o + 2) * rw + U8(o + 1);
    src = (const uint8_t *)img;
    map(room_bank);
    while (h--) { memcpy(dst, src, w); dst += rw; src += w; }
    map(GBANK);
    need_redraw = 1;
    return 1;
}

static void rebuild_map(void)
{
    uint8_t i, id;
    map(room_bank);
    memcpy(roommap, (const uint8_t *)room_map, (uint16_t)room_w * ROOM_ROWS);
    map(GBANK);
    for (i = 0; i < nrobj; i++) {
        id = robj[i];
        if (obj_owner[id] == OWN_ROOM && !(U8(obj_off(id) + 5) & OF_ACTOR)) blit_obj(id);
    }
    need_redraw = 1;
}

/* sala bitmap: devolve o fundo sob o objeto e redesenha os objetos presentes que o cruzam */
/* objeto com imagem no estado atual, na sala atual (nao e ator nem item de alguem) */
static uint8_t bm_drawn(uint8_t k)
{
    uint16_t p = obj_off(k);
    return obj_owner[k] == OWN_ROOM && !(U8(p + 5) & OF_ACTOR) && U8(p) == cur_room &&
           U16(p + 10 + (obj_state[k] ? 2 : 0));
}

static void bm_refresh(uint8_t id)
{
    uint16_t o = obj_off(id), p;
    uint8_t x1 = U8(o + 1), y1 = U8(o + 2), x2 = x1 + U8(o + 3), y2 = y1 + U8(o + 4), i, k, a, b, grow = 1;
    /* a imagem de um objeto que encosta na area cobre tambem o que esta ao lado dela (ex.: armario
       aberto e a guia dentro): a area cresce ate incluir tudo que sera redesenhado */
    while (grow) {
        grow = 0;
        for (i = 0; i < nrobj; i++) {
            k = robj[i];
            if (!bm_drawn(k)) continue;
            p = obj_off(k); a = U8(p + 1); b = U8(p + 2);
            if (a < x2 && x1 < a + U8(p + 3) && b < y2 && y1 < b + U8(p + 4)) {
                if (a < x1) { x1 = a; grow = 1; }
                if (b < y1) { y1 = b; grow = 1; }
                if (a + U8(p + 3) > x2) { x2 = a + U8(p + 3); grow = 1; }
                if (b + U8(p + 4) > y2) { y2 = b + U8(p + 4); grow = 1; }
            }
        }
    }
    bm_cells(x1, y1, x2 - x1, y2 - y1, room_pat, room_col, 1);
    for (i = 0; i < nrobj; i++) {
        k = robj[i];
        if (!bm_drawn(k)) continue;
        p = obj_off(k);
        if (U8(p + 1) < x2 && x1 < U8(p + 1) + U8(p + 3) && U8(p + 2) < y2 && y1 < U8(p + 2) + U8(p + 4))
            blit_obj(k);
    }
}

static void refresh_obj(uint8_t id)
{
    if (room_bitmap) bm_refresh(id); else rebuild_map();
}

static void draw_room(void)
{
    uint8_t r;
    const uint8_t *p = roommap + camx;
    vdp_waddr(NAMETBL + ((uint16_t)ROW_ROOM << 5));
    if (!room_lit) {
        uint16_t n = 512;
        while (n--) VDP_DATA = 0;
        return;
    }
    for (r = 0; r < ROOM_ROWS; r++) { out_row32(p); p += room_w; }
}

/* ------------------------------------------------------------------ walkboxes */
static uint8_t box_at(uint16_t x, uint8_t y)
{
    uint8_t b;
    for (b = 0; b < nbox; b++)
        if (x >= bx1[b] && x <= bx2[b] && y >= by1[b] && y <= by2[b]) return b;
    return 0xFF;
}

/* leva (x,y) para dentro da box mais proxima; devolve a box */
static uint8_t clamp_box(uint16_t *x, uint8_t *y)
{
    uint8_t b, best = 0, cy;
    uint16_t cx, d, bestd = 0xFFFF;
    b = box_at(*x, *y);
    if (b != 0xFF) return b;
    for (b = 0; b < nbox; b++) {
        cx = *x < bx1[b] ? bx1[b] : (*x > bx2[b] ? bx2[b] : *x);
        cy = *y < by1[b] ? by1[b] : (*y > by2[b] ? by2[b] : *y);
        d = (cx > *x ? cx - *x : *x - cx) + (cy > *y ? cy - *y : *y - cy);
        if (d < bestd) { bestd = d; best = b; }
    }
    b = best;
    *x = *x < bx1[b] ? bx1[b] : (*x > bx2[b] ? bx2[b] : *x);
    *y = *y < by1[b] ? by1[b] : (*y > by2[b] ? by2[b] : *y);
    return b;
}

static void set_waypoint(Actor *a)
{
    uint8_t i, n, k;
    for (i = 0; i < 6; i++) {
        if (a->box == a->fbox) { a->tx = a->fx; a->ty = a->fy; a->nbox = a->fbox; }
        else {
            k = a->box * nbox + a->fbox;
            n = nexthop[k];
            if (n == 0xFF) { a->walking = 0; return; }
            k = a->box * nbox + n;
            a->tx = gx[k]; a->ty = gy[k]; a->nbox = n;
        }
        if (a->tx != a->x || a->ty != a->y) { a->walking = 1; return; }
        if (a->box == a->fbox) { a->walking = 0; a->frame = 0; return; }
        a->box = a->nbox;
    }
    a->walking = 0;
}

static void place_actor(Actor *a)
{
    if (a->room == cur_room && nbox) { uint16_t x = a->x; uint8_t y = a->y; a->box = clamp_box(&x, &y); }
}

static void walk_actor(Actor *a, uint16_t x, uint8_t y)
{
    if (a->room != cur_room || !nbox) { a->x = a->fx = x; a->y = a->fy = y; a->walking = 0; return; }
    a->fbox = clamp_box(&x, &y);
    a->fx = x; a->fy = y;
    place_actor(a);
    set_waypoint(a);
}

static void update_actor(Actor *a)
{
    if (!a->walking) return;
    if ((a->flags & AF_SLOW) && (frame_count & 1)) return;
    if (a->x < a->tx) { a->x += (a->tx - a->x >= 2) ? 2 : 1; a->dir = 0; }
    else if (a->x > a->tx) { a->x -= (a->x - a->tx >= 2) ? 2 : 1; a->dir = 1; }
    if (a->y < a->ty) a->y++;
    else if (a->y > a->ty) a->y--;
    if (++a->anim >= 5) { a->anim = 0; a->frame = (a->frame == 1) ? 2 : 1; }
    if (a->x == a->tx && a->y == a->ty) {
        if (a->box != a->nbox) a->box = a->nbox;
        set_waypoint(a);
    }
}

/* ------------------------------------------------------------------ camera / carga de sala */
static uint8_t cam_for(uint16_t x)
{
    int16_t t = (int16_t)(x >> 3) - 16, maxc = room_w - 32;
    if (t < 0) t = 0;
    if (t > maxc) t = maxc;
    return (uint8_t)t;
}

static void update_camera(void)
{
    int16_t sc = (int16_t)(actors[ego].x >> 3) - camx;
    if (sc < 9 || sc > 22) cam_target = cam_for(actors[ego].x);
    if (camx < cam_target) { camx++; need_redraw = 1; cam_moved = 1; }
    else if (camx > cam_target) { camx--; need_redraw = 1; cam_moved = 1; }
}

static void start_thread(uint16_t pc, uint8_t flags);

static void load_room(uint8_t room)
{
    uint16_t re = U16(H_ROOMS) + (uint16_t)(room - 1) * ROOM_ENT, rh, pat, col, bx, nh, gt, entry;
    uint8_t bank, n, i, nn;
    room_bank = U8(re);
    rh = U16(re + 1);
    map(room_bank);
    room_w = U8(rh); n = U8(rh + 1);
    pat = U16(rh + 2); col = U16(rh + 4); room_map = U16(rh + 6);
    nbox = U8(rh + 8); bx = U16(rh + 9); nh = U16(rh + 11); gt = U16(rh + 13); entry = U16(rh + 15);
    for (i = 0; i < nbox; i++) {
        bx1[i] = U16(bx); bx2[i] = U16(bx + 2); by1[i] = U8(bx + 4); by2[i] = U8(bx + 5); bx += 6;
    }
    nn = nbox * nbox;
    for (i = 0; i < nn; i++) { nexthop[i] = U8(nh + i); gx[i] = U16(gt); gy[i] = U8(gt + 2); gt += 3; }
    vdp_reg(1, 0x82);
    room_bitmap = !n;
    room_pat = pat; room_col = col;
    if (room_bitmap) {
        vdp_waddr(0x0000); vdp_otir((const uint8_t *)pat, 1536);
        vdp_waddr(0x0800); vdp_otir((const uint8_t *)(pat + 1536), 2048);
        vdp_waddr(0x1000); vdp_otir((const uint8_t *)(pat + 3584), 512);
        vdp_waddr(0x2000); vdp_otir((const uint8_t *)col, 1536);
        vdp_waddr(0x2800); vdp_otir((const uint8_t *)(col + 1536), 2048);
        vdp_waddr(0x3000); vdp_otir((const uint8_t *)(col + 3584), 512);
    }
    else for (bank = 0; bank < 3; bank++) {
        vdp_waddr((uint16_t)bank << 11);
        vdp_otir((const uint8_t *)pat, (uint16_t)n << 3);
        vdp_waddr(0x2000 + ((uint16_t)bank << 11));
        vdp_otir((const uint8_t *)col, (uint16_t)n << 3);
    }
    map(GBANK);
    cur_room = room;
    room_lit = 1;
    nrobj = 0;
    for (i = 1; i <= nobj && nrobj < sizeof(robj); i++)
        if (U8(obj_off(i)) == room || (U8(obj_off(i) + 5) & OF_ACTOR)) robj[nrobj++] = i;
    for (i = 1; i <= nact; i++) { actors[i].walking = 0; place_actor(&actors[i]); }
    camx = cam_target = cam_for(actors[ego].x);
    rebuild_map();
    draw_room();
    need_redraw = 0;
    vdp_reg(1, 0xC2);
    hover = 0;
    if (entry) start_thread(entry, TF_ROOM);
}

static void kill_room_threads(void)
{
    uint8_t i;
    for (i = 0; i < NTHREADS; i++)
        if (threads[i].active && (threads[i].flags & TF_ROOM) && &threads[i] != cur_thread)
            threads[i].active = 0;
}

static void follow_ego(void)
{
    if (actors[ego].room != cur_room) { kill_room_threads(); load_room(actors[ego].room); }
}

static void set_state(uint8_t id, uint8_t v)
{
    obj_state[id] = v;
    if (U8(obj_off(id)) != cur_room || obj_owner[id] != OWN_ROOM) return;
    if (!blit_obj(id)) refresh_obj(id);
}

/* ------------------------------------------------------------------ sprites */
static void spr(uint8_t y, uint8_t x, uint8_t pat, uint8_t color)
{
    VDP_DATA = y; VDP_DATA = x; VDP_DATA = pat << 2; VDP_DATA = color;
}

static void update_sprites(void)
{
    uint8_t list[MAXACT], n = 0, i, j, t, k;
    vdp_waddr(SAT);
    if (cutscene) spr(0xC0, 0, CURSOR_PAT, 15);
    else {
        uint8_t hx = U8(H_CURHOT), hy = U8(H_CURHOT + 1);
        spr(cur_y - hy - 1, cur_x < hx ? 0 : cur_x - hx, CURSOR_PAT, 15);
        /* mais de um jogavel na sala: seta sobre a cabeca de quem esta selecionado */
        for (i = 1; i <= nact; i++)
            if (i != ego && (actors[i].flags & AF_PLAYABLE) && actors[i].room == cur_room) {
                Actor *e = &actors[ego];
                int16_t mx = (int16_t)e->x - (int16_t)((uint16_t)camx << 3) - 8;
                uint8_t top = ROOM_Y + e->y - (U8(cos_off(e->cos) + 1) == 2 ? 30 : 14);
                if (mx >= 0 && mx <= 240) spr(top - 16 - ((frame_count >> 3) & 2), mx, MARKER_PAT, 11);
                break;
            }
    }
    for (i = 1; i <= nact; i++)
        if (actors[i].room == cur_room && cur_room) {
            /* ordena por y decrescente (quem esta mais perto da tela fica na frente) */
            for (j = n; j > 0 && actors[list[j - 1]].y < actors[i].y; j--) list[j] = list[j - 1];
            list[j] = i; n++;
        }
    for (k = 0; k < n; k++) {
        Actor *a;
        uint16_t co;
        int16_t sx;
        uint8_t sy, base, f;
        t = list[n > 1 ? (k + frame_count) % n : k];   /* 2+ atores (4 sprites) + cursor passam de 4/linha: rotaciona (flicker) */
        a = &actors[t];
        co = cos_off(a->cos);
        sx = (int16_t)a->x - (int16_t)((uint16_t)camx << 3) - 8;
        if (sx < 0 || sx > 240) continue;
        f = a->frame << 1;
        if (U8(co + 1) == 2) {
            uint8_t legs = U8(co + 6) + a->dir * 6 + f;
            sy = ROOM_Y + a->y - 30;
            base = U8(co) + (a->dir << 1);
            spr(sy - 1, sx, base, U8(co + 2));
            spr(sy + 15, sx, legs, U8(co + 4));
            spr(sy - 1, sx, base + 1, U8(co + 3));
            spr(sy + 15, sx, legs + 1, U8(co + 5));
        } else {
            sy = ROOM_Y + a->y - 14;
            base = U8(co) + a->dir * 6;
            spr(sy - 1, sx, base + f, U8(co + 2));
            spr(sy - 1, sx, base + 1 + f, U8(co + 3));
        }
    }
    VDP_DATA = 208;
}

/* ------------------------------------------------------------------ sentenca / verbos */
static uint16_t verb_entry(uint8_t v) { return U16(H_VERBS) + (uint16_t)(v - 1) * 6; }

static void draw_verbs(void)
{
    uint8_t v;
    for (v = 1; v <= U8(H_NVERBS); v++) {
        uint16_t e = verb_entry(v);
        print_at(U8(e), U8(e + 1), PTR(U16(e + 2)));
        vdp_waddr(NAMETBL + ((uint16_t)U8(e) << 5) + U8(e + 1) + U8(e + 5));
        VDP_DATA = TILE_HLVERB + v - 1;                 /* letra de atalho em destaque */
    }
}

static void update_sentence(void)
{
    char *p = sbuf;
    if (cutscene) { clear_row(ROW_SENT); return; }
    p = cat(p, PTR(U16(verb_entry(verb) + 2)));
    if (obj1) {
        *p++ = ' '; p = cat(p, obj_name(obj1));
        if (with_wait || obj2) {
            uint8_t o2 = obj2 ? obj2 : hover;
            p = cat(p, verb == V_GIVE ? UI(UI_TO) : UI(UI_WITH));
            if (o2 && o2 != obj1) { *p++ = ' '; p = cat(p, obj_name(o2)); }
        }
    } else if (hover) {
        *p++ = ' '; p = cat(p, obj_name(hover));
    }
    *p = 0;
    print_line(ROW_SENT, sbuf);
}

static void reset_sentence(void) { verb = V_WALK; obj1 = obj2 = with_wait = 0; }

static void execute_sentence(void)
{
    uint8_t t = obj2 ? obj2 : obj1;
    uint16_t o = obj_off(t);
    Actor *e = &actors[ego];
    update_sentence();
    sentence_busy = 1;
    pending = 1;
    if (U8(o + 5) & OF_ACTOR) {
        Actor *a = &actors[U8(o + 18)];
        walk_actor(e, e->x < a->x ? a->x - 20 : a->x + 20, a->y);
    } else if (obj_owner[t] == OWN_ROOM) {
        walk_actor(e, U16(o + 6), U8(o + 8));
    }
}

static uint16_t find_script(uint8_t id, uint8_t v, uint8_t w)
{
    uint16_t p = U16(obj_off(id) + 16);
    while (U8(p) != 0xFF) {
        if (U8(p) == v && U8(p + 1) == w) return U16(p + 2);
        p += 4;
    }
    return 0;
}

static void run_sentence(void)
{
    uint8_t t = obj2 ? obj2 : obj1, w = obj2 ? obj1 : 0;
    uint16_t s = find_script(t, verb, w), o = obj_off(t);
    actors[ego].dir = 0;
    if (!s && verb == V_GIVE && obj2 && (U8(o + 5) & OF_ACTOR) && obj_owner[obj1] == ego) {
        uint8_t ai = U8(o + 18);
        if (actors[ai].flags & AF_PLAYABLE) {          /* DAR entre personagens jogaveis: embutido */
            obj_owner[obj1] = ai;
            draw_inventory();
            show_msg(ai, UI(UI_THANKS));
            reset_sentence(); sentence_busy = 0; update_sentence();
            return;
        }
    }
    if (!s) s = U16(U16(H_DEFAULTS) + ((uint16_t)verb << 1));
    reset_sentence();
    if (s) start_thread(s, TF_SENTENCE);
    else sentence_busy = 0;
    update_sentence();
}

static void object_clicked(uint8_t id)
{
    if (with_wait) {
        if (id == obj1) return;
        obj2 = id;
        execute_sentence();
        return;
    }
    obj1 = id;
    if ((verb == V_USE || verb == V_GIVE) && obj_owner[id] == ego) { with_wait = 1; update_sentence(); return; }
    execute_sentence();
}

static void set_ego(uint8_t id)
{
    ego = id;
    reset_sentence();
    follow_ego();
    cam_target = cam_for(actors[ego].x);
    draw_inventory();
    update_sentence();
}

static void switch_ego(void)
{
    uint8_t n = ego, i;
    for (i = 0; i < nact; i++) {
        n = n % nact + 1;
        if ((actors[n].flags & AF_PLAYABLE) && n != ego && actors[n].room) { set_ego(n); return; }  /* sala 0 = fora de cena */
    }
    show_msg(NARRATOR, UI(UI_ALONE));          /* ninguem mais em cena ainda */
}

/* ------------------------------------------------------------------ entrada */
static uint8_t read_input(void)
{
    uint8_t k, r = 0, j;
    PPI_C = (PPI_C & 0xF0) | 8;               /* linha 8: setas + espaco */
    k = PPI_B;
    if (!(k & 0x20)) r |= 1;
    if (!(k & 0x40)) r |= 2;
    if (!(k & 0x10)) r |= 4;
    if (!(k & 0x80)) r |= 8;
    if (!(k & 0x01)) r |= 16;
    PPI_C = (PPI_C & 0xF0) | 6;               /* linha 6: F1 F2 */
    k = PPI_B;
    if (!(k & 0x20)) r |= 32;
    if (!(k & 0x40)) r |= 64;
    PSG_ADDR = 15; j = PSG_RD; PSG_ADDR = 15; PSG_WR = j & 0xBF;   /* joystick porta 1 */
    PSG_ADDR = 14; j = PSG_RD;
    r |= (~j) & 0x1F;
    return r;
}

static void update_hover(void)
{
    uint8_t row = cur_y >> 3, col = cur_x >> 3, h = 0;
    if (cur_room && row >= ROW_ROOM && row < ROW_ROOM + ROOM_ROWS)
        h = obj_at(((uint16_t)camx << 3) + cur_x, cur_y - ROOM_Y);
    else if (row >= ROW_INV)
        h = inv_at((row - ROW_INV) * 3 + (col >= 21 ? 2 : col >= 11 ? 1 : 0));
    if (h != hover) { hover = h; if (!sentence_busy) update_sentence(); }
}

static void select_verb(uint8_t v)
{
    if (v == V_SWITCH) { switch_ego(); return; }
    verb = v; obj1 = obj2 = with_wait = 0;
    update_sentence();
}

static void click(void)
{
    uint8_t row = cur_y >> 3, col = cur_x >> 3, v;
    if (sentence_busy) return;
    if (row >= ROW_ROOM && row < ROW_ROOM + ROOM_ROWS) {
        if (!cur_room) return;
        if (hover) object_clicked(hover);
        else {
            reset_sentence();
            update_sentence();
            walk_actor(&actors[ego], ((uint16_t)camx << 3) + cur_x, cur_y - ROOM_Y);
        }
    } else if (row >= ROW_VERB && row < ROW_VERB + 3) {
        for (v = 1; v <= U8(H_NVERBS); v++) {
            uint16_t e = verb_entry(v);
            if (row == U8(e) && col >= U8(e + 1) && col < U8(e + 1) + 8) {
                select_verb(v);
                return;
            }
        }
    } else if (row >= ROW_INV && hover) {
        object_clicked(hover);
    }
}

static void show_password(void);
static void enter_password(void);
static uint8_t scan_key(void);
static uint8_t last_key;

/* atalhos de teclado: letra destacada do verbo; 1-6 = item do inventario */
static void hotkeys(void)
{
    uint8_t k = scan_key(), v, id;
    if (k == last_key) return;
    last_key = k;
    if (!k || sentence_busy) return;
    if (k >= '1' && k <= '6') {
        id = inv_at(k - '1');
        if (id) object_clicked(id);
        return;
    }
    for (v = 1; v <= U8(H_NVERBS); v++)
        if (U8(verb_entry(v) + 4) == k) { select_verb(v); return; }
}

static void handle_input(void)
{
    uint8_t in = read_input(), sp, moved = 0;
    uint16_t t;
    if ((in & 64) && !(prev_in & 64)) { enter_password(); prev_in = 0xFF; return; }   /* F2: sempre (ate no FIM) */
    if (cutscene) {
        if ((in & 16) && !(prev_in & 16) && msg_timer > 1) msg_timer = 1;   /* espaco pula fala */
        prev_in = in;
        return;
    }
    if (in & 15) { if (hold < 255) hold++; } else hold = 0;
    sp = hold > 8 ? 3 : 1;
    if (in & 1) { cur_y = cur_y > sp ? cur_y - sp : 0; moved = 1; }
    if (in & 2) { t = cur_y + sp; cur_y = t > 191 ? 191 : (uint8_t)t; moved = 1; }
    if (in & 4) { cur_x = cur_x > sp ? cur_x - sp : 0; moved = 1; }
    if (in & 8) { t = cur_x + sp; cur_x = t > 255 ? 255 : (uint8_t)t; moved = 1; }
    if (moved || cam_moved || (frame_count & 3) == 0) update_hover();   /* atores se movem: revalida */
    cam_moved = 0;
    if ((in & 16) && !(prev_in & 16)) click();
    hotkeys();
    if (!sentence_busy && !pending && (in & 32) && !(prev_in & 32)) show_password();
    prev_in = in;
}

/* ------------------------------------------------------------------ VM */
static void start_thread(uint16_t pc, uint8_t flags)
{
    uint8_t i;
    for (i = 0; i < NTHREADS; i++)
        if (!threads[i].active) {
            threads[i].pc = pc; threads[i].delay = 0; threads[i].wait = W_NONE;
            threads[i].flags = flags; threads[i].active = 1;
            return;
        }
}

static void end_thread(Thread *t)
{
    t->active = 0;
    if (t->flags & TF_SENTENCE) { sentence_busy = 0; update_sentence(); }
}

static Actor *act(uint8_t id) { return &actors[id ? id : ego]; }

static uint8_t near(uint8_t a, uint8_t b, uint8_t d)
{
    Actor *pa = act(a), *pb = act(b);
    uint16_t dx = pa->x > pb->x ? pa->x - pb->x : pb->x - pa->x;
    uint8_t dy = pa->y > pb->y ? pa->y - pb->y : pb->y - pa->y;
    return pa->room == pb->room && dx < d && dy < (d >> 1) + 8;
}

static void run_thread(Thread *t)
{
    uint16_t pc = t->pc, x;
    uint8_t op, a, b, c, budget = 200, cond;
    Actor *p;
    while (budget--) {
        op = U8(pc++);
        switch (op) {
        case OP_END: end_thread(t); return;
        case OP_BREAK: t->pc = pc; return;
        case OP_DELAY: t->delay = U8(pc++); t->pc = pc; return;
        case OP_SAY:
            a = U8(pc++);
            show_msg(a, PTR(pc));
            pc += strlen(PTR(pc)) + 1;
            break;
        case OP_SAYB: {                            /* fala guardada num banco de textos: quem, banco, ponteiro */
            const char *src;
            char *d = msgtxt;
            a = U8(pc); src = PTR(U16(pc + 2));
            map(U8(pc + 1));
            while ((*d++ = *src++) && d < msgtxt + sizeof(msgtxt) - 1) ;
            *d = 0;
            map(GBANK);
            pc += 4;
            show_msg(a, msgtxt);
            break;
        }
        case OP_WAITMSG: t->wait = W_MSG; t->pc = pc; return;
        case OP_WALK:
            a = U8(pc); x = U16(pc + 1); b = U8(pc + 3); pc += 4;
            walk_actor(act(a), x, b);
            break;
        case OP_WAITWALK: t->warg = U8(pc++); t->wait = W_WALK; t->pc = pc; return;
        case OP_PUT:
            p = act(U8(pc)); p->room = U8(pc + 1); p->x = p->fx = U16(pc + 2); p->y = p->fy = U8(pc + 4);
            pc += 5;
            p->walking = 0; p->frame = 0;
            if (p == &actors[ego]) { if (p->room != cur_room) play_sfx(SFX_PORTA); follow_ego(); }
            else place_actor(p);
            break;
        case OP_SETSTATE: a = U8(pc++); b = U8(pc++); set_state(a, b); break;
        case OP_PICKUP: case OP_DESTROY: case OP_GIVE:
            a = U8(pc++);
            if (op == OP_GIVE) { b = U8(pc++); b = b ? b : ego; }
            else b = op == OP_PICKUP ? ego : OWN_GONE;
            c = obj_owner[a];
            obj_owner[a] = b;
            if (op == OP_PICKUP) { obj_state[a] = 0; play_sfx(SFX_PEGAR); }
            if (c == OWN_ROOM && U8(obj_off(a)) == cur_room) refresh_obj(a);
            draw_inventory();
            break;
        case OP_SETVAR: a = U8(pc++); vars[a] = U8(pc++); break;
        case OP_INCVAR: vars[U8(pc++)]++; break;
        case OP_JUMP: pc = U16(pc); break;
        case OP_CUTSCENE:
            cutscene = U8(pc++);
            if (cutscene) reset_sentence();
            update_sentence();
            break;
        case OP_FACE: p = act(U8(pc)); p->dir = U8(pc + 1); pc += 2; break;
        case OP_START: case OP_STARTGLOBAL:
            start_thread(U16(pc), op == OP_START ? (t->flags & TF_ROOM) : 0); pc += 2; break;
        case OP_LIGHTS: room_lit = U8(pc++); need_redraw = 1; hover = 0; break;
        case OP_SETEGO: a = U8(pc++); set_ego(a); break;
        case OP_SOUND: play_sfx(U8(pc++)); break;
        case OP_MUSIC: a = U8(pc++); if (a != mus_id || !(mus_p[0] | mus_p[1])) play_music(a); break;   /* mesma musica tocando: segue */
        /* --- condicionais: avaliam cond e saltam quando cond == 0 --- */
        case OP_IFSTATENE: case OP_IFSTATEEQ:
            cond = obj_state[U8(pc)] == U8(pc + 1);
            if (op == OP_IFSTATEEQ) cond = !cond;
            pc = cond ? pc + 4 : U16(pc + 2);
            break;
        case OP_IFVARNE: case OP_IFVAREQ:
            cond = vars[U8(pc)] == U8(pc + 1);
            if (op == OP_IFVAREQ) cond = !cond;
            pc = cond ? pc + 4 : U16(pc + 2);
            break;
        case OP_IFNOTOWNED: case OP_IFOWNED:
            cond = obj_owner[U8(pc)] == ego;
            if (op == OP_IFOWNED) cond = !cond;
            pc = cond ? pc + 3 : U16(pc + 1);
            break;
        case OP_IFNOTEGO: case OP_IFEGO:
            cond = U8(pc) == ego;
            if (op == OP_IFEGO) cond = !cond;
            pc = cond ? pc + 3 : U16(pc + 1);
            break;
        case OP_IFNOTNEAR: case OP_IFNEAR:
            cond = near(U8(pc), U8(pc + 1), U8(pc + 2));
            if (op == OP_IFNEAR) cond = !cond;
            pc = cond ? pc + 5 : U16(pc + 3);
            break;
        case OP_IFNOTINROOM: case OP_IFINROOM:
            cond = act(U8(pc))->room == U8(pc + 1);
            if (op == OP_IFINROOM) cond = !cond;
            pc = cond ? pc + 4 : U16(pc + 2);
            break;
        default: end_thread(t); return;
        }
    }
    t->pc = pc;
}

static void run_threads(void)
{
    uint8_t i;
    for (i = 0; i < NTHREADS; i++) {
        Thread *t = &threads[i];
        if (!t->active) continue;
        if (t->delay) { t->delay--; continue; }
        if (t->wait == W_MSG && msg_timer) continue;
        if (t->wait == W_WALK && act(t->warg)->walking) continue;
        t->wait = W_NONE;
        cur_thread = t;
        run_thread(t);
        cur_thread = 0;
    }
}

/* ------------------------------------------------------------------ estado inicial */
static void reset_world(void)
{
    uint8_t id;
    uint16_t a;
    memset(vars, 0, sizeof(vars));
    for (id = 1; id <= nobj; id++) { obj_state[id] = U8(obj_off(id) + 9); obj_owner[id] = OWN_ROOM; }
    for (id = 1; id <= nact; id++) {
        Actor *p = &actors[id];
        a = U16(H_ACTORS) + (uint16_t)(id - 1) * 8;
        p->cos = U8(a); p->room = U8(a + 1); p->x = p->fx = U16(a + 2); p->y = p->fy = U8(a + 4);
        p->dir = U8(a + 5); p->color = U8(a + 6); p->flags = U8(a + 7);
        p->walking = 0; p->frame = 0;
    }
}

/* ------------------------------------------------------------------ senha
   Campos salvos vem da tabela H_SAVE (tipo, indice, bits). Bits 0-7 = checksum; depois os campos.
   Os bits de dados sao embaralhados por um LFSR semeado pelo checksum; 5 bits por caractere. */
enum { SV_VAR, SV_STATE, SV_OWNER, SV_ROOM, SV_EGO };
static const char PWCHARS[] = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
static uint8_t pw[12], pwbit, pwlen;     /* ate 96 bits (20 caracteres) */
static char    pwin[20];                 /* caracteres digitados */

static void pw_put(uint8_t v, uint8_t n)
{
    while (n--) { if (v & 1) pw[pwbit >> 3] |= 1 << (pwbit & 7); v >>= 1; pwbit++; }
}

static uint8_t pw_get(uint8_t n)
{
    uint8_t v = 0, i;
    for (i = 0; i < n; i++) { if (pw[pwbit >> 3] & (1 << (pwbit & 7))) v |= 1 << i; pwbit++; }
    return v;
}

static uint8_t pw_check(void)
{
    uint8_t c = 0x3C, i;
    uint8_t end = pwlen > 13 ? 12 : 8;          /* senhas de ate 64 bits: calculo original */
    for (i = 1; i < end; i++) c = (uint8_t)(((c << 1) | (c >> 7)) + pw[i]);
    return c;
}

static void pw_scramble(void)
{
    uint8_t lf = pw[0] ^ 0x6D, b, end = pwlen * 5;
    if (!lf) lf = 1;
    for (b = 8; b < end; b++) {
        if (lf & 1) pw[b >> 3] ^= 1 << (b & 7);
        lf = (lf >> 1) ^ ((lf & 1) ? 0xB8 : 0);
    }
}

static uint8_t *sv_ptr(uint8_t kind, uint8_t i)
{
    switch (kind) {
    case SV_VAR: return &vars[i];
    case SV_STATE: return &obj_state[i];
    case SV_OWNER: return &obj_owner[i];
    case SV_ROOM: return &actors[i].room;
    default: return &ego;
    }
}

static void pw_len(void)
{
    uint8_t i, bits = 8;
    uint16_t t = U16(H_SAVE);
    for (i = 0; i < U8(H_NSAVE); i++) bits += U8(t + i * 3 + 2);
    pwlen = (bits + 4) / 5;
}

static void show_password(void)
{
    uint8_t i, n, v, mask;
    uint16_t t = U16(H_SAVE);
    char *p;
    memset(pw, 0, sizeof(pw));
    pwbit = 8;
    for (i = 0; i < U8(H_NSAVE); i++, t += 3) {
        n = U8(t + 2); mask = (1 << n) - 1;
        v = *sv_ptr(U8(t), U8(t + 1));
        if (U8(t) == SV_OWNER && v == OWN_GONE) v = mask;
        pw_put(v, n);
    }
    pw[0] = pw_check();
    pw_scramble();
    if (!U8(H_NSAVE)) return;
    p = cat(sbuf, UI(UI_PW_LABEL));
    for (pwbit = 0, i = 0; i < pwlen; i++) {
        if (i && !(i % 5)) *p++ = ' ';
        *p++ = PWCHARS[pw_get(5)];
    }
    *p = 0;
    show_msg(NARRATOR, sbuf);
    msg_timer = 600;
}

static void load_password(void)
{
    uint8_t i, n, v, mask, b;
    uint16_t t = U16(H_SAVE);
    reset_world();
    pwbit = 8;
    for (i = 0; i < U8(H_NSAVE); i++, t += 3) {
        n = U8(t + 2); mask = (1 << n) - 1;
        v = pw_get(n);
        if (U8(t) == SV_OWNER && v == mask) v = OWN_GONE;
        *sv_ptr(U8(t), U8(t + 1)) = v;
    }
    for (i = 0; i < NTHREADS; i++) threads[i].active = 0;
    cutscene = 0; sentence_busy = 0; pending = 0;
    for (i = 1; i <= nact; i++) {            /* jogaveis: no ponto de entrada da sala salva */
        Actor *a = &actors[i];
        if (!(a->flags & AF_PLAYABLE)) continue;
        t = U16(H_ROOMS) + (uint16_t)(a->room - 1) * ROOM_ENT;
        b = i == ego ? 0 : 28;
        a->x = a->fx = U16(t + 3) + b; a->y = a->fy = U8(t + 5);
    }
    cur_room = 0;
    set_ego(ego);
}

/* digita uma senha (teclado: letras/numeros, BS apaga, RETURN confirma, ESC cancela) */
static uint8_t scan_key(void)
{
    uint8_t row, bit, k;
    for (row = 0; row < 8; row++) {
        PPI_C = (PPI_C & 0xF0) | row;
        k = ~PPI_B;
        if (!k) continue;
        for (bit = 0; bit < 8; bit++) {
            if (!(k & (1 << bit))) continue;
            if (row == 0) return '0' + bit;
            if (row == 1) return bit < 2 ? '8' + bit : 0;
            if (row >= 2 && row <= 5) {
                int8_t idx = (int8_t)((row - 2) * 8 + bit - 6);
                if (idx >= 0 && idx < 26) return 'A' + idx;
            }
            if (row == 7) return bit == 5 ? 8 : bit == 7 ? 13 : bit == 2 ? 27 : 0;
        }
    }
    return 0;
}

static void enter_password(void)
{
    uint8_t n = 0, last = 0xFF, k, i, j, ok;
    char *p;
    if (!U8(H_NSAVE)) return;
    play_music(0);
    show_msg(NARRATOR, UI(UI_PW_PROMPT));
    for (;;) {
        p = sbuf;
        for (i = 0; i < pwlen; i++) { if (i && !(i % 5)) *p++ = ' '; *p++ = i < n ? pwin[i] : '-'; }
        *p = 0;
        print_line(ROW_MSG + 1, sbuf);
        do { wait_vblank(); sound_frame(); k = scan_key(); if (k != last) { last = k; if (k) break; } } while (1);
        if (k == 27) { clear_msg(); return; }
        if (k == 8) { if (n) n--; continue; }
        if (k == 13) break;
        for (j = 0; j < 32 && PWCHARS[j] != k; j++) ;
        if (j < 32 && n < pwlen) pwin[n++] = k;
    }
    ok = n == pwlen;
    /* converte os caracteres em bits */
    memset(pw, 0, sizeof(pw));
    for (pwbit = 0, i = 0; i < n; i++) {
        for (j = 0; PWCHARS[j] != pwin[i]; j++) ;
        pw_put(j, 5);
    }
    if (ok) {
        pw_scramble();
        ok = pw_check() == pw[0];
        for (i = pwlen * 5; ok && i < 96; i++) if (pw[i >> 3] & (1 << (i & 7))) ok = 0;   /* sobra = 0 */
    }
    if (!ok) { show_msg(NARRATOR, UI(UI_PW_BAD)); return; }
    load_password();
    show_msg(NARRATOR, UI(UI_PW_OK));
}

/* ------------------------------------------------------------------ main */
/* ------------------------------------------------------------------ abertura e menu */
static void load_font(uint8_t color)        /* fonte nos 3 bancos; banco 2 na cor da interface */
{
    uint8_t bank;
    for (bank = 0; bank < 3; bank++) {
        vdp_write(((uint16_t)bank << 11) + TILE_SPACE * 8, (const uint8_t *)U16(H_FONT), 64 * 8);
        vdp_fill(0x2000 + ((uint16_t)bank << 11) + TILE_SPACE * 8, bank == 2 ? U8(H_UICOLOR) : color, 64 * 8);
    }
}

/* teclas do menu: 1 cima, 2 baixo, 16 espaco/return/disparo, 32 esc */
static uint8_t menu_in(void)
{
    uint8_t in = read_input() & 0x13, k = scan_key();
    return in | (k == 13 ? 16 : k == 27 ? 32 : 0);
}

/* espera uma tecla nova (a que ja estava apertada na entrada nao conta) */
static uint8_t menu_key(void)
{
    uint8_t in, k;
    prev_in = menu_in();
    for (;;) {
        wait_vblank();
        sound_frame();
        in = menu_in();
        k = in & ~prev_in;
        prev_in = in;
        if (k) return k;
    }
}

static void show_help(void)
{
    uint16_t pg;
    const char *s;
    uint8_t r;
    load_font(U8(H_UICOLOR));
    for (pg = U16(H_HELP); U16(pg); pg += 2) {
        vdp_fill(NAMETBL, TILE_SPACE, 768);
        for (s = PTR(U16(pg)), r = 1; s; r++) {
            print_at(r, 1, s);
            while (*s && *s != '|') s++;
            s = *s ? s + 1 : 0;
        }
        print_line(23, UI(UI_HELPKEYS));
        if (menu_key() & 32) break;
    }
}

static void title_screen(void)
{
    static const uint8_t arrow[8] = { 0x00, 0x60, 0x78, 0x7E, 0x78, 0x60, 0x00, 0x00 };
    uint8_t sel = 0, k, i;
    if (!U8(H_TITLE)) return;
    play_music(U8(H_TMUSIC));
    for (;;) {
        load_room(U8(H_TITLE));
        vdp_write(0x1000 + TILE_HLNUM * 8, arrow, 8);           /* seta do menu (padrao livre do banco 2) */
        vdp_fill(0x3000 + TILE_HLNUM * 8, U8(H_UICOLOR), 8);
        vdp_fill(0x2000 + TILE_SPACE * 8, U8(H_UICOLOR), 64 * 8);  /* titulo na cor da interface */
        for (i = 18; i < 24; i++) clear_row(i);
        print_line(0, UI(UI_TITLE));
        print_at(ROW_VERB, 10, UI(UI_START));
        print_at(ROW_VERB + 1, 10, UI(UI_HELP));
        print_line(23, UI(UI_MENUKEYS));
        do {
            vdp_waddr(NAMETBL + ((uint16_t)ROW_VERB << 5) + 8); VDP_DATA = sel ? TILE_SPACE : TILE_HLNUM;
            vdp_waddr(NAMETBL + ((uint16_t)(ROW_VERB + 1) << 5) + 8); VDP_DATA = sel ? TILE_HLNUM : TILE_SPACE;
            k = menu_key();
            if (k & 3) sel = !sel;
        } while (!(k & 16));
        if (!sel) break;
        show_help();
    }
    play_music(0);
    prev_in = 0xFF;
    vdp_reg(1, 0x82);
    vdp_fill(NAMETBL, TILE_SPACE, 768);
    load_font(0xF1);
}

void main(void)
{
    uint8_t id;
    for (id = 0; id < 8; id++) {
        static const uint8_t regs[8] = { 0x02, 0x82, 0x06, 0xFF, 0x03, 0x36, 0x07, 0x01 };
        vdp_reg(id, regs[id]);
    }
    vdp_fill(0, 0, 0x4000);
    map(GBANK);
    nobj = U8(H_NOBJ);
    nact = U8(H_NACT);
    for (id = 1; id <= nobj; id++) objoff[id] = U16(H_OBJECTS) + (uint16_t)(id - 1) * 20;
    reset_world();
    verb = V_WALK;
    for (id = nact; id; id--) if (actors[id].flags & AF_PLAYABLE) ego = id;
    pw_len();
    psg(7, 0xBC);
    psg(8, 0); psg(9, 0); psg(10, 0);
    load_font(0xF1);
    for (id = 1; id <= U8(H_NVERBS); id++) {     /* letras de atalho em destaque (so no banco 2) */
        uint16_t e = verb_entry(id);
        uint8_t ch = PTR(U16(e + 2))[U8(e + 5)];
        vdp_write(0x1000 + (TILE_HLVERB + id - 1) * 8, (const uint8_t *)U16(H_FONT) + (ch - 32) * 8, 8);
        vdp_fill(0x3000 + (TILE_HLVERB + id - 1) * 8, HL_COLOR, 8);
    }
    for (id = 1; id <= 6; id++) {
        vdp_write(0x1000 + (TILE_HLNUM + id) * 8, (const uint8_t *)U16(H_FONT) + ('0' + id - 32) * 8, 8);
        vdp_fill(0x3000 + (TILE_HLNUM + id) * 8, HL_COLOR, 8);
    }
    {   /* padroes dos figurinos e, logo depois na ROM, a seta e o cursor (62 e 63) */
        const uint8_t *sp = (const uint8_t *)U16(H_SPRITES);
        uint16_t n = (uint16_t)U8(H_NSPR) * 32;
        vdp_write(SPRPAT, sp, n);
        vdp_write(SPRPAT + MARKER_PAT * 32, sp + n, 64);
    }
    vdp_fill(NAMETBL, TILE_SPACE, 768);
    title_screen();
    draw_verbs();
    update_sentence();
    draw_inventory();
    vdp_reg(1, 0xC2);

    start_thread(U16(H_BOOT), 0);
    for (;;) {
        wait_vblank();
        update_sprites();
        sound_frame();
        if (need_redraw) { draw_room(); need_redraw = 0; }
        handle_input();
        for (id = 1; id <= nact; id++) update_actor(&actors[id]);
        if (cur_room) update_camera();
        if (pending && !actors[ego].walking) { pending = 0; run_sentence(); }
        run_threads();
        if (msg_timer && !--msg_timer) clear_msg();
        frame_count++;
    }
}
