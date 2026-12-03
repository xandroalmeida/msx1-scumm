"""Imagens das salas geradas pelo Codex (skill imagens-codex) para Os Rios do Céu.

Tecnica da Estacao Kraken e da Festa do Arthur: pintura cinematografica SEM pessoas, convertida pelo
conversor 'spatial' (screen2.mjs). As pessoas que nao sao atores sao pixel art (pessoas.py), carimbada na
VRAM depois da conversao (bitmap.stamp).

Cada sala tem uma imagem BASE (fundo: itens ausentes, objetos no estado sem imagem) e VARIACOES (a
mesma sala com objetos em outro estado); o build recorta de cada variacao so o retangulo do objeto.
states: estados dos objetos com imagem; None = ausente (item pego, escondido).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    'rios_pessoas_man', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pessoas.py'))
_P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_P)

STYLE = (
    'Detailed, beautiful cinematic digital painting for a science-fiction point-and-click adventure game '
    'that starts in the dry backlands (sertao) of Bahia, Brazil, in 2091, during a drought, and goes to '
    'space. Side view (flat front view, like a theater stage), realistic materials, dramatic but soft light, '
    'rich atmosphere. It will be converted to the MSX1 palette, so: strong contrast, big readable shapes, '
    'saturated colors (deep blue, cyan, green, magenta, red, orange, warm yellow), neutral grays only for '
    'metal and concrete; NO desaturated blue-gray surfaces, NO glossy mirror floors, NO fine noise, NO tiny '
    'details, NO text, NO letters, NO logos, NO people (characters are added later by the game). Where the '
    'scene asks for an EMPTY SPOT for a character, leave that area plain and calm (flat wall or flat sky '
    'behind it, nothing standing there). Keep the floor (bottom quarter) clear and matte so characters can '
    'walk. Wide 2:1 landscape.'
)

ROOMS = {
    'QUARTO': dict(
        desc='A 10-year-old girl\'s bedroom in a simple adobe house in the Chapada Diamantina, late afternoon '
             'golden light, seen from FAR AWAY (wide view, small furniture, like a dollhouse cut-away): the '
             'door is only about a third of the image height. Warm ochre plastered walls filling most of the '
             'image, a dark wooden ceiling strip with exposed beams at the top, dark red-brown wooden floor. Far '
             'left: a small closed wooden door standing on the floor. Left-center: a small open wooden window '
             'showing the dry plateau mesas under a clear cloudless blue sky, no antenna. Center: a low wooden '
             'desk with an old ham radio (dark gray box with a glowing amber dial and two black knobs) on it, '
             'and an EMPTY corner of the desk to its right. Right of the desk: a child\'s drawing of rain '
             'clouds pinned on the wall, and a low bed with a magenta and red patchwork quilt. Far right: a '
             'CLOSED wooden wardrobe with two doors, a bit taller than the door.',
        base={'JANELA': 0, 'CAIXINHA': None, 'ARMARIO': 0, 'VARA': None},
        variants=[
            ('alt', 'Three changes: (1) a long bamboo fishing rod sticks out of the window, tied upright to the '
                    'window frame like a radio antenna, with a thin black wire going down to the radio; (2) a '
                    'small hand-made wooden music box (red-orange, with a little brass crank) sits on the empty '
                    'right corner of the desk; (3) the wardrobe on the right is OPEN: clothes on a shelf at the '
                    'top and a long bamboo fishing rod with a reel standing upright inside.',
             {'JANELA': 1, 'CAIXINHA': 0, 'ARMARIO': 1, 'VARA': 1}),
            ('vazio', 'The wardrobe on the right is OPEN and there is NO fishing rod inside: only clothes on the '
                      'top shelf and an empty dark interior.',
             {'ARMARIO': 1, 'VARA': None}),
        ]),
    'HANGAR': dict(
        desc='Backyard of a small farmhouse in the dry Bahia backlands, late afternoon, clear deep blue sky with '
             'no clouds, reddish table mountains (mesas) on the horizon, cracked red earth ground, wide view. Far '
             'left: the low ochre adobe back wall of the house (its roof edge at mid height) with a SMALL wooden '
             'back door (about a third of the image height) standing on the ground. Left: an EMPTY patch of '
             'ground next to a LOW, small wooden workbench (waist high) with a few tools. Center and right, under an open shed with a '
             'corrugated zinc roof on wooden posts: a small yellow single-engine crop-duster airplane in side '
             'view (propeller on the LEFT, tail on the right), low wing, cockpit with cyan glass. Far right: a '
             'dirt road leaving the yard between dry bushes.',
        base={'CILINDRO': None},
        variants=[
            ('ini', 'A heavy silver metal gas cylinder (about knee-high, with a blue stripe and a dark valve on '
                    'top) stands upright on the ground in front of the workbench, on the left.',
             {'CILINDRO': 0}),
        ]),
    'VILA': dict(
        desc='The dusty main square of a small village in the Bahia backlands during a long drought, midday, '
             'harsh sun, clear deep blue sky, no trees. Left: a small whitewashed colonial chapel with a blue '
             'door and a little bell tower; in its shade, a wooden bench with an EMPTY seat (flat white wall '
             'behind it, nobody sitting). Center: a big red billboard on a pole with a large yellow water drop '
             'symbol (no text). Right: a red and yellow kiosk that sells water: a wide counter window with a '
             'dark EMPTY interior (nobody inside) and a row of blue plastic water jugs stacked in front of the '
             'counter. Cracked red earth ground.',
        base={},
        variants=[],
        sprites=_P.SPRITES['VILA']),
    'PLATAFORMA': dict(
        desc='The rocket launch pad at Alcantara, Maranhao, Brazil, at dusk: a purple-to-orange sunset sky over '
             'a calm blue sea on the horizon. Concrete pad in the foreground. Far left: a small yellow '
             'crop-duster airplane parked. Left-center: EMPTY flat concrete with the plain sky and sea behind it. '
             'Center: a small dark metal hologram projector box on the ground with a faint cyan glow above it '
             '(empty air, no figure). Right-center: a tall red steel service tower (lattice) with an elevator. '
             'Right: a tall white rocket with blue bands and fins standing on the pad, its nose cone near the '
             'top edge.',
        base={},
        variants=[],
        sprites=_P.SPRITES['PLATAFORMA']),
    # ------------------------------------------------------------------ ato 2: a nave e o outro lado
    'CABINE': dict(
        desc='Cockpit of the Brazilian spaceship IRAUNA, seen from inside, full-body scale (a person would be '
             'a quarter of the image height). Deep blue paneled walls with thin cyan light strips, dark blue '
             'matte floor. Top center: a huge wide panoramic window showing deep space with the planet Neptune '
             '(deep blue, on the left of the window) and a gigantic glowing portal like a ring of liquid glass '
             'and cyan-white light (right of the window), stars. Left wall: a round dark panel with one big '
             'glowing cyan eye (the ship AI). Under the window: a long navigation console with colored buttons '
             'and small screens. Far right: a closed sliding metal door to the cargo hold.',
        base={'JANELA_C': 0},
        variants=[
            ('boitata', 'The view in the panoramic window changes: no Neptune, no ring portal. Instead: in the '
                        'center-right a tiny blinding white neutron star with two long cyan-blue jets crossing '
                        'the window diagonally like a lighthouse beam; on the left a small white-and-pale-blue '
                        'ice planet; in the middle a small vivid green planet; a faint magenta nebula.',
             {'JANELA_C': 1}),
        ]),
    'PORAO': dict(
        desc='Cargo hold and small laboratory of the spaceship IRAUNA, full-body scale. Deep blue paneled walls '
             'with cyan light strips, dark matte floor. Far left: a closed sliding metal door. Left floor: an '
             'EMPTY flat floor corner (nothing there). Left-center on the wall: a black sealed electronic box '
             'with a glowing RED light and a yellow light, wired into the wall with cables (a suspicious add-on). '
             'Center-right: two empty metal shelves on the wall. Right: a big round airlock hatch with yellow '
             'hazard frame.',
        base={'TATU_BOLA': 0, 'MODULO': 0, 'TANQUE': None, 'FRASCO': None},
        sprites=_P.SPRITES['PORAO'],
        variants=[
            ('ini', 'On the two empty wall shelves in the center-right: a short silver metal sample tank (left) '
                    'and a slim glass cryogenic flask with a white cap and a faint blue glow (right).',
             {'TANQUE': 0, 'FRASCO': 0}),
            ('apagado', 'The black sealed box on the left wall is now DEAD: its red and yellow lights are OFF '
                        '(dark), a thin wisp of smoke.',
             {'MODULO': 1}),
            ('tatu', '(copy of the base: the robot is stamped by the game)', {'TATU_BOLA': 1}),
        ]),
    'BOIA': dict(
        desc='Outer space beside a wormhole near Neptune, full-body scale for an astronaut standing on the hull. '
             'The bottom quarter is the flat light-gray metal hull of the spaceship (the floor). Far left on the '
             'hull: a small closed airlock hatch. Upper left: the planet Neptune, deep blue. Upper right: a '
             'gigantic glowing ring portal of cyan-white light like liquid glass. Center-right: a white '
             'cylindrical relay buoy (taller than a person) floating just above the hull, with a thin antenna and '
             'a red blinking light on top and a SMALL dark square hatch near its base. Stars.',
        base={}, variants=[]),
    'MAIRA': dict(
        desc='The ice planet Maira, at night, full-body scale: a vast flat sea of transparent glassy ice with '
             'trapped bubbles, under huge green and cyan auroras in a deep blue-black sky. Far left: a small white '
             'landing module (lander) standing on legs. Center-left: the wreck of an old white space probe half '
             'stuck in the ice. Center-right: a dark narrow crack in the ice floor (EMPTY, nothing inside). Far '
             'right: the dark mouth of a blue ice cave. The ice floor in the bottom quarter is flat and matte.',
        base={'BROCA': None},
        variants=[
            ('broca', 'A yellow handheld ice drill with a silver bit lies inside the dark crack in the ice, '
                      'center-right.', {'BROCA': 0}),
        ]),
    'GRUTA': dict(
        desc='Inside a blue ice cave on the planet Maira, full-body scale: deep blue icy walls and icicles. Far '
             'left: the dark exit tunnel. Center: a big glowing vein of bright cyan crystal ice in the wall (the '
             'helium ice), shining. Matte blue ice floor.',
        base={}, variants=[]),
    'CLAREIRA': dict(
        desc='A clearing in an alien bioluminescent forest on the planet Caapora, full-body scale. Dark indigo '
             'night sky with a tiny blinding white neutron star in the upper right and two long cyan jets. Tall '
             'dark trees with glowing green and cyan leaves at the far left and far right. Left: a small white '
             'landing module on legs. Center-left: an old spaceship covered with glowing green vines. Center-right: '
             'a small camping stove with an orange flame on the ground and an EMPTY spot beside it (plain dark '
             'forest behind, nobody there). Far right: a glowing trail entering the forest. Dark green matte ground.',
        base={'RUI': 0},
        variants=[('sem', '(copy of the base: Rui is stamped by the game)', {'RUI': 1})],
        sprites=_P.SPRITES['CLAREIRA']),
    'RIO': dict(
        desc='A river of glowing plankton in the alien forest of Caapora, full-body scale, night, tiny white '
             'neutron star with cyan jets in the sky. Left third: the near bank of dark green matte ground with '
             'glowing trees behind. Middle: a wide river of luminous cyan-green water crossing the scene from top '
             'to bottom, glowing. Right: the far bank, with a huge dark tree trunk in the distance. No bridge, '
             'no rope.',
        base={'CORDA': 0},
        variants=[
            ('corda', 'A taut beige rope is stretched across the glowing river, from a stake on the near bank '
                      '(left) to a root on the far bank (right).', {'CORDA': 1}),
        ]),
    'ORVALHEIRA': dict(
        desc='The ORVALHEIRA, a gigantic mother tree in the alien forest of Caapora, full-body scale, night: a '
             'colossal dark trunk in the center with huge roots, its wide canopy filling the whole top of the '
             'image, covered with many CLOSED pale flower buds, lit by the harsh white-blue light of a tiny '
             'neutron star. Far left: the path back to the river. Dark green matte ground.',
        base={'COPA': 0},
        variants=[
            ('sombra', 'A huge red-and-white parachute is spread over the top of the canopy, casting deep shadow; '
                       'in the shadow all the flowers are OPEN and glowing bright cyan-green, releasing a mist of '
                       'tiny floating points of light (spores).', {'COPA': 1}),
        ]),
    'TITULO': dict(
        desc='Title screen, deep space: the planet Neptune, huge and deep blue with soft cyan cloud bands, in the '
             'lower left; in the upper right, a gigantic glowing portal (a wormhole) like a ring of liquid glass '
             'and cyan-white light, bending the starlight around it; scattered stars, a faint magenta nebula. '
             'Epic, beautiful, quiet. The top row of the image is plain dark space (the title text goes there).',
        base={},
        variants=[]),
}
