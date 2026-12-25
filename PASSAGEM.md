# PASSAGEM DE BASTAO - CRIME AND PUNISHMENT (RPG / VISUAL NOVEL)

## 1. ESTADO ATUAL (PATCH 036 CONCLUIDO)
* **Branch de trabalho:** `claude/project-thread-29aljo` (PR 1, ainda nao mesclada em `main`).
* **Engine:** Python 3.12 + pygame-ce, 1280x720 interno, modulos de ate 120 linhas em `src/`, PT/EN, LM Studio local com falas escritas de reserva.
* **Executavel:** gerar com `build.bat` (os saves ao lado do .exe sao preservados).

## 2. ONDE MEXER
* Regras, tempos e premios da busca por cenario: `data/search_profiles.json` (logica em `src/search_rules.py` e `src/search_events.py`; carta do achado em `src/search_card.py`).
* Noites: `data/nights.json`. Provas, sussurros e ataques de panico: `data/mind.json`. Subida e queda do pavor: `src/mind.py`. As quatro provas: `src/mind_games.py`.
* Musica por lugar e volume: `data/music.json`. Origem e licenca das gravacoes: `assets/audio/CREDITOS.md`.
* Aviso de jogo mudo no Windows: `src/win_sound.py`. Agua, lampioes e relampagos da tela inicial: `src/water_fx.py`. Pinos do mapa, custo e rota das viagens: `src/travel.py`.
* Leitura da fala digitada (traco, neutro ou sem sentido): `src/line_reader.py`. A IA so classifica; os efeitos sao os mesmos de uma fala pronta, em `src/impact.py`.
* Roteiro dos sete dias (passos obrigatorios e o que cada um abre): `data/story.json`, logica em `src/story.py`. Acoes de cada lugar (cha, esmola, ajuda) e onde se pode esperar: `src/local_acts.py`; barra de acoes: `src/action_bar.py`.
* Tracos: mudar sempre por `psyche.shift` (opostos e soma maxima). Falas da voz dominante: `data/voice_lines.json`. Pericias, precos e ganho de lucidez: `src/skills.py`.
* Jornadas salvas: caminhos em `SLOTS` (`src/save_system.py`), tela em `src/slots_view.py`. `slot1.json` e o salvamento automatico.
* Molduras, couro e latao da interface: `src/ornament.py`. Fotos do diario e do dossie: `src/old_photo.py`.
* Peso de cada tom de fala: `src/impact.py`. Falas de reserva: `data/dialogue_beats.json`. Eventos do amanhecer: `data/day_events.json`.
* Rostos: `assets/images/personagens/<nome>/<nome>_<emocao>.png` (neutro, preocupado, raiva, triste, aliviado, desconfiado); os de Raskolnikov nas noites sao `raskolnikov_sem_chapeu_<medo|panico|vertigem|paranoia|exausto|choro>.png`.

## 3. PENDENCIAS
* Ouvir e ajustar os sons gerados por codigo (`sfx_*.wav`, `amb_*.wav`) e o volume das cinco gravacoes novas.
* Sentir na mao a dificuldade das quatro provas e o ritmo do pavor; os numeros estao nos JSON acima.
* Para outros livros: separar em uma pasta por livro os dados, imagens e trilha que hoje ficam em `data/` e `assets/`.
* Patch 037: acontecimentos do livro, duelo do artigo "Sobre o crime" (revista "Fala Periodica"), Evangelho de Sonia, sonho do cavalo, Nastacia como centro de noticias, jornais legiveis na mochila, missoes paralelas e minigames.
* Patch 038: icones, barras tematicas, conquistas com arte, personagens no cenario, versoes noturnas, transicoes com paisagem e narrador.
* Patch 039: mais comodos e lugares, referencias historicas e de outros livros, vozes em ingles.
