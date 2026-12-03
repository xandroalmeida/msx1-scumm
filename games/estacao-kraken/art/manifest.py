"""Imagens das salas geradas pelo Codex (experimento): o que gerar, com que estados e com que prompt.

Cada sala tem uma imagem BASE (o que aparece onde nenhum objeto desenha a sua imagem: itens ausentes,
objetos "sumidos") e VARIACOES (a mesma sala com objetos em outro estado). O build (tools/sfc.py)
usa a base como fundo e recorta de cada variacao so o retangulo do objeto (campo 'art' do objeto).

states: estados dos objetos com imagem nesta imagem; None = objeto ausente (item pego, escondido).
change: o que muda em relacao a base (instrucao de edicao para o Codex).
"""

STYLE = (
    'Detailed cinematic digital painting for a point-and-click adventure game, side view of a room '
    '(flat front view, like a theater stage), realistic materials and soft volumetric lighting. '
    'It will be converted to the MSX1 palette, so: strong contrast, big readable shapes, saturated '
    'colors (deep blue, cyan, green, magenta, orange, warm yellow), neutral grays only for metal; '
    'NO desaturated blue-gray surfaces, NO glossy mirror floors, NO fine noise, NO tiny details, '
    'NO text, NO logos, NO people. Keep the floor (bottom quarter) clear and matte so characters can walk. '
    'Wide 2:1 landscape.'
)

ROOMS = {
    'LAB': dict(
        desc='Quarantine biology lab on Saturn\'s moon Titan: blue paneled walls, ceiling lights. Left: heavy '
             'sliding door with a red alarm lamp above it; a small square control panel on the wall right of '
             'the door. Center: tall glass incubator tank with glowing green spherical cultures. Right: '
             'workbench with a microscope and a closed drawer under the bench; round porthole with Saturn '
             'in an orange sky at the top right.',
        base={'PORTA_LAB': 0, 'PAINEL': 0, 'GAVETA': 0, 'BISTURI': None},
        variants=[
            ('alt', 'The sliding door on the left is OPEN (dark corridor visible inside the doorway); the small '
                    'wall panel next to it has its cover removed showing colored wires; the drawer under the '
                    'bench is pulled OPEN and a slim silver laser scalpel lies inside it.',
             {'PORTA_LAB': 1, 'PAINEL': 1, 'GAVETA': 1, 'BISTURI': 1}),
            ('gaveta', 'The drawer under the bench is pulled OPEN and it is EMPTY.',
             {'GAVETA': 1, 'BISTURI': None}),
        ]),
    'CORREDOR': dict(
        desc='Wide central corridor of the base: blue walls, big panoramic window in the middle showing the '
             'orange haze and dunes of Titan. Left: sliding door to the lab with an intercom box beside it. '
             'Right-center: sliding door to the hydroponics bay with a green sign. Far right: open archway '
             'to the east ring.',
        base={'PORTA_ISO': 0, 'PORTA_HIDRO': 0, 'FAISCA_OFF': None},
        variants=[
            ('ini', 'Both sliding doors (lab on the left, hydroponics on the right) are OPEN, and a small '
                    'gray maintenance robot on tank treads lies switched off, tipped on its side on the '
                    'floor in the middle.',
             {'PORTA_ISO': 1, 'PORTA_HIDRO': 1, 'FAISCA_OFF': 0}),
        ]),
    'HIDRO': dict(
        desc='Hydroponics bay: rows of green lettuce under long purple-pink grow lights; exit door on the '
             'left; an irrigation pump machine on the right with an empty round energy-cell socket.',
        base={'LUZES': 0, 'CELULA': None},
        variants=[
            ('ini', 'A glowing cyan cylindrical energy cell is plugged into the socket of the pump on the right.',
             {'CELULA': 0}),
            ('apagado', 'The grow lights are switched OFF: the plants are dark and the room is dimmer.',
             {'LUZES': 1}),
        ]),
    'ANEL': dict(
        desc='East ring corridor: archway to the left; a row of sliding doors with colored signs (infirmary '
             'red cross, living quarters yellow, workshop orange, command cyan); at the far right a heavy '
             'yellow-and-black reactor door with a radiation symbol.',
        base={'PORTA_CMD': 0, 'MACACO_POS': None},
        variants=[
            ('macaco', 'A red hydraulic jack stands on the floor at the bottom of the command door (the '
                       'cyan-signed door, which is welded shut with a glowing orange weld seam).',
             {'MACACO_POS': 1}),
            ('aberta', 'The command door (cyan sign) is OPEN, a dark-blue room visible inside; no weld.',
             {'PORTA_CMD': 1}),
        ]),
    'ENFERMARIA': dict(
        desc='Small infirmary: exit door on the left, a medical bed in the center, a heart monitor on the '
             'wall, a white medical cabinet with an open shelf on the right.',
        base={'CAPSULA': None},
        variants=[('ini', 'A small white-and-cyan oxygen capsule stands on the shelf of the cabinet.',
                   {'CAPSULA': 0})]),
    'ALOJAMENTOS': dict(
        desc='Crew living quarters: exit door on the left, metal bunk beds, a poster of planet Earth on the '
             'wall, the commander\'s tall locker on the right.',
        base={'AQUECEDOR': None},
        variants=[
            ('ini', 'A small portable heater (switched off) sits on the floor below the poster.',
             {'AQUECEDOR': 0}),
            ('ligado', 'A small portable heater sits on the floor below the poster, switched ON and glowing '
                       'bright orange.', {'AQUECEDOR': 1}),
        ]),
    'OFICINA': dict(
        desc='Workshop: exit door on the left, a ventilation duct grille high on the wall, a tool pegboard, '
             'a torn spacesuit hanging, and a round airlock hatch on the right with hazard stripes.',
        base={'MACARICO': None, 'CHAVE': None, 'MACACO': None},
        variants=[('ini', 'On the workbench: a plasma torch and a big wrench; on the floor below: a red '
                          'hydraulic jack.', {'MACARICO': 0, 'CHAVE': 0, 'MACACO': 0})]),
    'MARGEM': dict(
        desc='Outside on Titan, shore of the Kraken Mare methane sea under an orange hazy sky with Saturn. '
             'Left: hull of the station with a round airlock. Center: a methane pump machine with a pipe '
             'going down to the dark purple sea. Right: a path towards an antenna tower.',
        base={'LACRE': None},
        variants=[('ini', 'The pump inlet next to the pipe is sealed by a glowing cyan-and-magenta alien '
                          'crystal growth.', {'LACRE': 0})]),
    'TORRE': dict(
        desc='Outside on Titan under an orange hazy sky with Saturn: a lattice antenna mast in the center '
             'with a dish at the top drooping down toward the ground; a signal recorder box with a magenta '
             'waveform screen on the right.',
        base={'ANTENA': 0, 'NAVE': None, 'ESPINHO_ANT': None},
        variants=[('alt', 'The dish on top of the mast now points UP to the sky; a black alien crystal '
                          'thorn is tied to the middle of the mast; a large magenta-and-cyan alien crystal '
                          'spaceship hovers in the sky at the top left.',
                   {'ANTENA': 1, 'NAVE': 1, 'ESPINHO_ANT': 1})]),
    'COMANDO': dict(
        desc='Command module: dark blue room, panoramic window with Saturn, three consoles with glowing '
             'screens, a duct grille high on the right and an open doorway to the data center on the right. '
             'Left: the entrance door, welded shut with a glowing orange weld seam.',
        base={'PORTA_CMD_IN': 0},
        variants=[('aberta', 'The entrance door on the left is OPEN (no weld), corridor visible inside.',
                   {'PORTA_CMD_IN': 1})]),
    'DADOS': dict(
        desc='Freezing data center: blue light, frost and icicles on the ceiling, tall server racks with '
             'blinking lights, a terminal with a hand scanner in the middle, an open doorway on the left and '
             'a closed round disposal hatch with hazard stripes on the right wall.',
        base={'ESCOTILHA': 0},
        variants=[('aberta', 'The round disposal hatch on the right wall is OPEN, a warm orange glow inside.',
                   {'ESCOTILHA': 1})]),
    'CONTROLE': dict(
        desc='Reactor control room: blue walls; an open doorway on the left; a big armored window showing a '
             'glowing cyan reactor core column; below it a shutdown console with a key slot and a red status '
             'bar; a heavy yellow-and-black door with a radiation symbol; an open doorway on the right to '
             'the evacuation dock.',
        base={'PAINEL_CHAVE': 0},
        variants=[('girada', 'A key is turned in the console\'s key slot and its status bar is green.',
                   {'PAINEL_CHAVE': 1})]),
    'REATOR': dict(
        desc='Inside the reactor chamber: dark ribbed walls, a huge glass column of bright cyan plasma in '
             'the center, an open doorway on the left.',
        base={'CAMPO': None, 'ESPINHO': None},
        variants=[
            ('ini', 'A black alien crystal thorn is stuck in the middle of the plasma column, surrounded by '
                    'a diamond-shaped magenta force field.', {'CAMPO': 0, 'ESPINHO': 0}),
            ('sem_campo', 'A black alien crystal thorn is stuck in the middle of the plasma column (no force '
                          'field).', {'CAMPO': None, 'ESPINHO': 0}),
        ]),
    'DOCA': dict(
        desc='Evacuation dock: warm rust-brown hangar with metal pillars, hazard stripes on the floor, an '
             'open doorway on the left, a launch control panel with a green screen, and an upright white '
             'escape capsule with a round window under a launch tube opening to the orange sky.',
        base={}, variants=[]),
    'TITULO': dict(
        desc='Title screen, NOT a room interior: an exterior wide establishing shot, like a photograph taken '
             'from a nearby ridge, of the Kraken research station on the shore of the Kraken Mare methane sea '
             'on Titan, at dusk. Thick orange haze sky, a big pale Saturn with its rings at the top right. '
             'The station: a low central dome with a glowing green greenhouse window on top, two boxy '
             'habitat modules (left with warm yellow lit windows, right with cyan lit windows) linked by '
             'tubes, a tall lattice antenna mast with a red beacon on the left, hazard-striped landing pad. '
             'Dark purple liquid methane sea behind the station, rust-brown rocky ground in front. Lonely, '
             'epic, a little ominous; no spaceship, no people.',
        base={}, variants=[]),
    'EPILOGO': dict(
        desc='Earth, months later: a wide green field of young sprouts in rows under a still-gray sky with '
             'a pale sun; a white supply spaceship climbing in the distance leaving a trail.',
        base={}, variants=[]),
}
