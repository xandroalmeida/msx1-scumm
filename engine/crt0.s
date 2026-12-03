; crt0 para MegaROM ASCII16 (MSX1). Banco 0 fixo na pagina 1 (engine), pagina 2 = banco de dados.
        .module crt0
        .globl  _main
        .globl  l__INITIALIZER, s__INITIALIZER, s__INITIALIZED

RSLREG  = 0x0138
ENASLT  = 0x0024
EXPTBL  = 0xFCC1

        .area   _HEADER (ABS)
        .org    0x4000
        .db     0x41, 0x42          ; "AB"
        .dw     init
        .dw     0, 0, 0, 0, 0, 0

        .area   _CODE
init:
        di
        ld      sp, #0xF380
        ; liga a pagina 2 (0x8000) no mesmo slot do cartucho (pagina 1)
        call    RSLREG
        rrca
        rrca
        and     #3
        ld      c, a
        ld      b, #0
        ld      hl, #EXPTBL
        add     hl, bc
        ld      a, (hl)
        and     #0x80
        or      c
        ld      c, a
        inc     hl
        inc     hl
        inc     hl
        inc     hl
        ld      a, (hl)
        and     #0x0C
        or      c
        ld      h, #0x80
        call    ENASLT
        di
        ld      a, #1                ; pagina 2 = banco 1 (dados globais e scripts)
        ld      (0x7000), a
        ; zera a RAM de dados e copia os inicializadores
        ld      hl, #0xC000
        ld      de, #0xC001
        ld      bc, #0x2FFF
        ld      (hl), #0
        ldir
        ld      bc, #l__INITIALIZER
        ld      a, b
        or      c
        jr      z, 1$
        ld      de, #s__INITIALIZED
        ld      hl, #s__INITIALIZER
        ldir
1$:     call    gsinit
        call    _main
2$:     jr      2$

        .area   _HOME
        .area   _CODE
        .area   _INITIALIZER
        .area   _GSINIT
gsinit:
        .area   _GSFINAL
        ret
        .area   _DATA
        .area   _INITIALIZED
        .area   _BSEG
        .area   _BSS
        .area   _HEAP
