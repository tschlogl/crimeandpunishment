# PASSAGEM DE BASTAO - CRIME AND PUNISHMENT (RPG / VISUAL NOVEL)

## 1. ESTADO ATUAL (PATCH 032 CONCLUIDO)
* **Branch de trabalho:** `claude/project-thread-29aljo` (ainda nao mesclada em `main`).
* **Engine:** Python 3.12 + pygame-ce, 1280x720 interno, modulos de ate 120 linhas em `src/`, PT/EN, LM Studio local com falas escritas de reserva.
* **Executavel:** gerar com `build.bat` (os saves ao lado do .exe sao preservados).

## 2. ONDE MEXER
* Peso de cada tom de fala: `src/impact.py` (tabela `TONES`).
* Falas de abertura, opcoes e respostas de reserva: `data/dialogue_beats.json`.
* Eventos do amanhecer: `data/day_events.json`. Pistas: `data/clues.json`. Posicao dos objetos: `data/item_spots.json`.
* Luzes, chuva, neblina e febre: `src/scene_fx.py`. Retratos: `src/portrait_fx.py` e `src/portrait_cut.py`.

## 3. PENDENCIAS
* Ouvir e ajustar os tres sons novos (`amb_chuva`, `sfx_coracao`, `sfx_sino`), gerados por codigo.
* Katerina, Svidrigailov, Ilia e Volkov tem um retrato so; a emocao aparece por cor. Sheets 2x2 deixariam a troca de rosto real.
