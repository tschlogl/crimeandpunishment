# PASSAGEM DE BASTAO - CRIME AND PUNISHMENT (RPG / VISUAL NOVEL)

## 1. ESTADO ATUAL (PATCH 034 CONCLUIDO)
* **Branch de trabalho:** `claude/project-thread-29aljo` (PR 1, ainda nao mesclada em `main`).
* **Engine:** Python 3.12 + pygame-ce, 1280x720 interno, modulos de ate 120 linhas em `src/`, PT/EN, LM Studio local com falas escritas de reserva.
* **Executavel:** gerar com `build.bat` (os saves ao lado do .exe sao preservados).

## 2. ONDE MEXER
* Regras, tempos e premios da busca por cenario: `data/search_profiles.json` (logica em `src/search_rules.py` e `src/search_events.py`; carta do achado em `src/search_card.py`).
* Noites: `data/nights.json`. Provas, sussurros e ataques de panico: `data/mind.json`. Subida e queda do pavor: `src/mind.py`. As quatro provas: `src/mind_games.py`.
* Musica por lugar e volume: `data/music.json`. Origem e licenca das gravacoes: `assets/audio/CREDITOS.md`.
* Aviso de jogo mudo no Windows: `src/win_sound.py`. Agua, lampioes e relampagos da tela inicial: `src/water_fx.py`. Pinos do mapa: `COORDS` em `src/map_view.py`.
* Molduras, couro e latao da interface: `src/ornament.py`. Fotos do diario e do dossie: `src/old_photo.py`.
* Peso de cada tom de fala: `src/impact.py`. Falas de reserva: `data/dialogue_beats.json`. Eventos do amanhecer: `data/day_events.json`.
* Rostos: `assets/images/personagens/<nome>/<nome>_<emocao>.png` (neutro, preocupado, raiva, triste, aliviado, desconfiado); os de Raskolnikov nas noites sao `raskolnikov_sem_chapeu_<medo|panico|vertigem|paranoia|exausto|choro>.png`.

## 3. PENDENCIAS
* Ouvir e ajustar os sons gerados por codigo (`sfx_*.wav`, `amb_*.wav`) e o volume das cinco gravacoes novas.
* Sentir na mao a dificuldade das quatro provas e o ritmo do pavor; os numeros estao nos JSON acima.
* Para outros livros: separar em uma pasta por livro os dados, imagens e trilha que hoje ficam em `data/` e `assets/`.
