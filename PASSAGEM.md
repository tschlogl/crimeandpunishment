# PASSAGEM DE BASTAO - CRIME AND PUNISHMENT (RPG / VISUAL NOVEL)

## 1. ESTADO ATUAL (PATCH 041 CONCLUIDO)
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
* Cenas do livro: textos em `data/book/*.txt` (lido por `src/book_text.py`), tela em `src/scene_view.py` e `src/scene_stage.py`, minigames em `src/scene_games.py`, `scene_games2.py` e `scene_games3.py` (nome e regra de cada um em `data/mind.json`). A cena so roda quando um passo de `data/story.json` aponta para ela; missoes paralelas ficam na lista `sides`.
* Novidades de Nastacia, Razumikhin, Zamiotov e Lebeziatnikov: `data/gossip.json` e `src/hub.py`. Jornais e "Fala Periodica": `data/press.json` e `src/press_view.py`.
* Lugar novo no mapa: `SCENES` e `PT_LOCS` (`src/game_state.py`), `COORDS` (`src/travel.py`), `data/locations.json` e `locations_pt.json`, `places.json`, `clues.json`, `search_profiles.json`, luzes em `src/scene_fx.py`, som em `src/dynamic_audio.py` e quem o abre em `data/story.json`.
* Texto dos lugares no mapa e o que muda de dia e de noite: `data/places.json`.
* Regras dos finais: `GameState.can_confess` e `porfiry_pact_ready` (`src/game_state.py`). A aba Destino (`draw_fate` em `src/dossier_psy.py`) repete os numeros a mao: mudou a regra, mude la tambem.
* A suspeita para em 95% ate o quinto dia (`GameState.suspicion`), e confissao publica e pacto so abrem a partir do sexto, para o miolo do livro caber na partida.
* Passagens narradas: textos, ceu e clima em `data/journeys.json`; voz em `assets/audio/narr/<passagem>_<linha>.ogg` (Kokoro, voz `bm_lewis`, velocidade 0.86; mudou o texto em ingles, gere o audio de novo); camadas em `assets/images/jornada` e `src/journey_land.py`.
* Vozes das cenas: `assets/audio/voz/<codigo>.ogg`, tocadas por `SceneView._speak`. O codigo sai de quem fala e do texto em ingles (`book_text.voice_id`): mudou o texto, a voz some ate rodar `python tools/vozes.py <pasta do Kokoro>`, que so gera o que falta. Voz e velocidade de cada personagem em `CAST`, no mesmo arquivo.
* Encontros secretos: missoes com `"secret": true` em `data/story.json` (nao aparecem na lista de objetivos; `act` e o texto do botao). Efeito `ach:<id>` numa fala da a conquista. Os boatos que dao a pista ficam em `data/gossip.json`.
* Personagens em pe na cena: `src/scene_cast.py` (tamanho e posicao de cada um). Versao noturna de um lugar: `assets/images/cenarios/noite/<mesmo nome>.jpg`; sem ela o jogo so escurece a pintura do dia.
* Icones, medalhas e gravuras: `assets/images/ui/icones`, `medalhas` (nome = id da conquista) e `finais`.
* Jornadas salvas: caminhos em `SLOTS` (`src/save_system.py`), tela em `src/slots_view.py`. `slot1.json` e o salvamento automatico.
* Molduras, couro e latao da interface: `src/ornament.py`. Fotos do diario e do dossie: `src/old_photo.py`.
* Peso de cada tom de fala: `src/impact.py`. Falas de reserva: `data/dialogue_beats.json`. Eventos do amanhecer: `data/day_events.json`.
* Rostos: `assets/images/personagens/<nome>/<nome>_<emocao>.png` (neutro, preocupado, raiva, triste, aliviado, desconfiado); os de Raskolnikov nas noites sao `raskolnikov_sem_chapeu_<medo|panico|vertigem|paranoia|exausto|choro>.png`.

## 3. PENDENCIAS
* Ouvir e ajustar os sons gerados por codigo (`sfx_*.wav`, `amb_*.wav`) e o volume das cinco gravacoes novas.
* Sentir na mao a dificuldade das quatro provas e o ritmo do pavor; os numeros estao nos JSON acima.
* Para outros livros: separar em uma pasta por livro os dados, imagens e trilha que hoje ficam em `data/` e `assets/`.
* Conferir de ouvido o volume do narrador em relacao a musica. Os rostos secundarios (patchs 038 e 040) so tem a expressao neutra.
* Os minigames das fontes e das cartas foram testados por programa; falta sentir a dificuldade na mao.
* Ouvir as vozes das cenas: escolha de cada voz e volume em relacao a musica. As conversas livres com a IA continuam sem voz.
