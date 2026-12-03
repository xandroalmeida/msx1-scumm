# Exemplo de cena no estilo da Estacao Kraken: observatorio com janela para Saturno.
# Coordenadas em pixels da sala (256x128). Rode:
#   .venv/bin/python .agents/skills/arte-msx1/scripts/render.py \
#       .agents/skills/arte-msx1/exemplos/observatorio.py build/arte/observatorio


def paint(c):
    kraken.interior(c, lights=(40, 216))                     # parede azul de placas + piso
    c.rect(72, 10, 112, 70, '#0a0a14')                       # moldura do janelao
    c.vgrad(76, 14, 104, 62, '#100818', '#3a1830')           # espaco
    for x, y in ((90, 22), (150, 30), (170, 18), (110, 60), (160, 64)):
        c.rect(x, y, 1, 1, '#ffffff')
    c.glow(128, 46, 34, '#ff9040', 0.3)                      # Saturno: halo, esfera e anel
    c.sphere(128, 46, 16, '#e0a050')
    c.line(98, 54, 158, 38, '#fff0c8', 1.5)
    c.cylinder(60, 70, 8, 26, '#8a9096')                     # pilastras de aco
    c.cylinder(188, 70, 8, 26, '#8a9096')
    c.panel(100, 82, 56, 14, '#2a8a5a')                      # console verde
    c.rect(106, 85, 20, 3, '#7af0c0'); c.rect(130, 85, 20, 3, '#f0d040')
    c.glow(128, 86, 26, '#40ffa0', 0.35)
    c.shadow(128, 104, 40, 5, 0.5)


def post(c):
    c.vignette(0.25)
