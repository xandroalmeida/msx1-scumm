# Arte das salas gerada pelo Codex

As 15 salas da Estação Kraken usam imagens geradas pelo Codex e **versionadas aqui**; o build só as
converte para Screen 2. O processo completo está na skill
[imagens-codex](../../../.agents/skills/imagens-codex/SKILL.md) e o gerador em `tools/codex_art.py`.

- `<sala>_base.jpg`: fundo da sala (itens ausentes, objetos no estado sem imagem própria).
- `<sala>_<variação>.jpg`: a sala com objetos em outro estado; o build recorta só o retângulo do objeto.
- `manifest.py`: estilo comum, descrição de cada sala, estados e instrução de cada variação.
- `ref/`: referências de composição pintadas pelo código (geradas, fora do Git).

```sh
.venv/bin/python tools/codex_art.py estacao-kraken torre_base --force --nota "antena caída para o chão"
ARTE_CODIGO=1 make GAME=estacao-kraken          # build com a pintura por código, sem a arte gerada
```
