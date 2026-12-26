## Patch 041 (2026-12-26) - O Caminho do Pacto
* **Dossie, aba Destino:** a confissao dizia "Dia 3 em diante", mas a regra e o dia 6. Corrigido. O pacto agora tambem mostra o dia 6 e como propor. A nota da confissao inclui o caminho do setimo dia, para quem contou a verdade a Sonia.
* **Aviso:** quando Porfiri passa a aceitar a proposta, o jogo avisa uma vez e anota no diario.
* **Cena da visita:** se o vinculo ainda nao basta, Porfiri convida voce a procura-lo antes do fim (fala nova, com voz).
* **Dificuldade mantida:** em partidas automaticas sem IA, quem buscou o pacto chegou a ele em 14 de 14; quem errava metade das falas, em 2 de 4; com poucas visitas, em 1 de 4; sendo grosseiro, em nenhuma de 4.

## Patch 040 (2026-12-25) - A Cozinha da Patroa & o Jardim de Verao
* **Dois lugares novos no mapa:** a cozinha da patroa, na mesma casa do quarto (nao gasta periodo), e o Jardim de Verao, que se abre no terceiro dia. Cada um com pintura de dia e de noite, texto proprio, regra de busca e pistas (agora sao 33 no total).
* **Cenas:** a historia do tiro de 4 de abril de 1866 no jardim, o prego vazio na cozinha e uma cena nova em que Praskovia Pavlovna fala da promissoria e da filha que morreu.
* **Minigames (scene_games3.py):** "As fontes", projetar tres fontes que alcancem todas as pracas, e "Tres, sete, as", seguir o as nas cartas de Hermann.
* **Rostos:** o sonhador, o homem do subsolo, o principe, Hermann, Akaki, a patroa, o jornaleiro, Polenka, o escrivao, a gente da praca e o desconhecido.
* **Pinturas de cena:** o vagao de terceira classe no sonho do principe, o quarto vazio ao lado do de Sonia e o campo no sonho do cavalinho.
* **Conquistas:** duas novas em "Encontros" e medalhas de bronze no lugar das que eram desenhadas por codigo.
* **Partidas antigas:** a cozinha ja aparece aberta em jornadas salvas antes deste patch.

## Patch 039 (2026-12-25) - Vozes & Gente de Outros Livros
* **Vozes nas cenas (tools/vozes.py, assets/audio/voz):** as falas das cenas do livro, da narracao e das novidades ganharam voz em ingles, uma por personagem, com legenda. A musica abaixa enquanto alguem fala. Opcao "Vozes das cenas".
* **Encontros (data/book/4_encontros.txt):** o sonhador de "Noites Brancas" na ponte, o homem do subsolo na taberna, o principe de "O Idiota" num sonho, Hermann de Puchkin na delegacia, o capote de Gogol no patio e o quarto vazio ao lado do de Sonia. Nao aparecem nos objetivos: Nastacia, Razumikhin e Zamiotov deixam escapar a pista.
* **Conquistas:** segunda pagina, "Encontros", com sete medalhas novas. Enquanto trancadas, mostram so um boato.
* **Correcao:** o sonho do cavalinho, anunciado no Patch 037, tinha ficado de fora e a mesma noite se repetia. Agora ele abre a primeira noite, reescrito sem nada explicito.

## Patch 038 (2026-12-25) - Narrador, Gravuras & Gente na Cena
* **Passagens narradas (journey_view.py, journey_land.py, data/journeys.json):** entre um dia e outro a paisagem corre em camadas e o narrador conta, em ingles com legenda, o que o jogador nao viu. Oito passagens: abertura, seis amanheceres e a estrada da Siberia. Espaco avanca, ESC pula, e ha a opcao "Narrador" para desligar so a voz. A musica abaixa enquanto ele fala.
* **Gente na cena (scene_cast.py):** quem esta no lugar aparece em pe, na luz da hora. Passar o mouse mostra o nome; clicar comeca a conversa.
* **Noite pintada (assets/images/cenarios/noite):** treze lugares ganharam versao noturna; ao entardecer o jogo mistura as duas. Vale tambem para a busca e para as cenas do livro.
* **Rostos novos:** Nastacia, Zamiotov, Marmeladov, Lujin, Lebeziatnikov e Nikolai.
* **Barra do alto:** icones pintados, tubos de vidro para suspeita (ferve acima de 70) e redencao. O vinculo virou um fio vermelho, frouxo ou esticado.
* **Conquistas e finais:** uma medalha de bronze por conquista e uma gravura por final, tambem na tela de encerramento e na cena da Siberia.
* **Nuvens e nevoa:** sumiu a emenda vertical que aparecia nas faixas.

## Patch 037 (2026-12-25) - O Livro Dentro do Jogo
* **Cenas (book.py, scene_view.py, data/book/):** 14 cenas principais, 9 paralelas e o epilogo, com retratos, escolhas que deixam marcas e consequencias em cenas seguintes. Entram os duelos com Porfiri, a leitura do Evangelho com Sonia, o homem que chama Raskolnikov de assassino, a confissao, a despedida da mae e a Siberia. Traducao propria do russo.
* **Missoes paralelas:** pedra do patio, Marmeladov, Lujin, jantar de luto, Katerina, Dunia e Svidrigailov. Perder uma nao trava a historia.
* **Minigames (scene_games.py, scene_games2.py):** pulso diante de Porfiri, manchetes, pedra, seguir na multidao, artigo rasgado, vela e pechincha. Perder muda a cena. Podem ser pulados, e ha a opcao "Minigames Mais Simples".
* **Novidades (hub.py, data/gossip.json):** Nastacia conta fofocas, diz o proximo passo e da sopa. Razumikhin, Zamiotov (sobe a suspeita) e Lebeziatnikov sabem cada um a sua parte.
* **Leituras (press_view.py, data/press.json):** um jornal por dia, com noticias que mudam conforme as escolhas, e a revista "Fala Periodica" com o artigo "Sobre o crime". Ficam na mochila.
* **Noites:** a primeira agora e o sonho do cavalo, sem nada explicito.
* **Ritmo:** suspeita para em 95% ate o quinto dia; confissao publica e pacto a partir do sexto. A confissao do pintor alivia a suspeita.
* **Lugares (data/places.json):** o mapa diz o que se faz em cada lugar; a cena ganhou texto proprio de dia e de noite, em letra menor.

## Patch 036 (2026-12-25) - Fala Digitada Blindada, Maquina de Escrever & Mapa Arrumado
* **Fala digitada (line_reader.py):** a IA so diz em qual traco a frase se encaixa, ou se e neutra ou sem sentido; as regras do jogo decidem o efeito, igual ao de uma fala pronta e com o mesmo teste de pericia. Ordens ao jogo, letras soltas e coisas fora de 1866 sao recebidas como delirio e nao mexem na mente. Repetir a mesma ideia nao rende. Sem a IA, uma regra por palavras assume e, na duvida, marca neutro. A tela mostra como a frase foi lida.
* **Confissao digitada:** agora pede confirmacao. Sonho, boato, hipotese e negacao nao contam.
* **Opcao "Escrever as Proprias Falas":** desligada, sobram so as falas prontas.
* **Sons gravados:** maquina de escrever mecanica com nove teclas alternadas, campainha, batida na madeira, porta abrindo e fechando, pagina e vozerio na praca e na taberna. Creditos em assets/audio/CREDITOS.md.
* **Mapa:** a escadaria fica junto do quarto, os nomes desviam dos pinos e dos retratos, e a rosa dos ventos da gravura voltou, num medalhao no canto.
* **IA local (lm_studio.py):** modelo que gasta a resposta inteira pensando e trocado por outro.

## Patch 035 (2026-12-25) - Roteiro dos Sete Dias, Mente em Disputa, Pericias & Jornadas Salvas
* **Roteiro (story.py, data/story.json):** cada dia tem passos a cumprir, mostrados numa faixa no alto da cena. Eles abrem lugares e pessoas aos poucos; entre um passo e outro a exploracao e livre. Passo perdido nao prende o jogo: o caminho abre no dia seguinte.
* **Mente (psyche.py, data/voice_lines.json):** os cinco tracos disputam espaco. Subir um derruba os opostos e a soma tem teto, entao nao da mais para encher todos. O traco dominante ocupa de uma a tres das quatro falas disponiveis.
* **Pericias (skills.py):** Academia, Persuasao, Observacao e Ruas sobem com pontos ganhos em passos do dia, noites, pistas e falas convincentes. Cada uma muda testes e uma regra do jogo.
* **Dossie (dossier_psy.py):** abas Psique, Pericias e Destino. Destino explica confissao, pacto, captura e canone, item por item.
* **Acoes (action_bar.py, local_acts.py):** entra "Mover-se". Cha, esmola e ajuda a Katerina sairam da mochila e ficam nos lugares certos. Esperar um periodo so sob um teto. A noite, "Voltar ao quarto e dormir" funciona de qualquer lugar.
* **Mapa (map_view.py, travel.py):** pinos de lacre, destino do dia pulsando, rota tracejada percorrida por uma carruagem, periodo de chegada informado antes de partir.
* **Jornadas salvas (slots_view.py):** seis lugares para salvar a mao, mais automatico, inicio do dia e jornada anterior. Carregar tambem pela pausa.
* **Textos:** conquistas sem simbolos de codigo e com os nomes na mesma grafia.

## Patch 034 (2026-12-25) - Som no Mudo do Windows, Pausa, Mapa sem Esticar & Tela Inicial Viva
* **Som (win_sound.py):** o jogo percebe quando o Mixer de Volume do Windows o deixou no mudo, avisa na tela e oferece o botao REATIVAR SOM.
* **Pausa (modal_view.py):** janela estreita, com titulo e botoes centralizados.
* **Mapa (map_view.py):** a gravura e recortada na proporcao do quadro em vez de esticada, com zoom na regiao do romance e pinos sobre ruas e canais.
* **Tela inicial (water_fx.py):** luz em cada lampiao da pintura, correnteza no canal e relampagos com trovao distante (desligam com "Reduzir Tontura e Tremor").
* **Viagem (story_view.py):** escurecer e clarear mais lentos entre os lugares.
* **Icone:** machado em medalhao na janela, na barra de tarefas e no executavel (assets/images/ui/icone.png e icone.ico).

## Patch 033 (2026-12-25) - Busca com Peso, Noites de Delirio & Visual de Epoca
* **Vasculhar (search_*.py, data/search_profiles.json):** o achado aparece numa carta na tela, com o cronometro parado, e so entra na mochila ou no diario depois da confirmacao. A janela continua aberta. Agora se segura o botao para remexer, e a lente esquenta perto do que esta escondido. Cinco tipos de busca conforme o lugar (calma, no escuro com fosforos, na multidao, com passos se aproximando e sob vigia), cada um com tempo, risco e recompensa proprios.
* **Mente (mind.py, night_view.py, mind_games.py, mind_fx.py):** pavor que sobe com suspeita, culpa, paranoia e madrugada. Quatro noites obrigatorias (dias 1, 3, 5 e 6: medo, vertigem, paranoia e panico), cada uma com cena, prova curta e tres escolhas. Ataque de panico quando o pavor passa do limite, no maximo um por dia. Sussurros, olhos, vultos, tontura e achados que nao existem. Opcao "Reduzir Tontura e Tremor".
* **Expressoes:** 54 retratos novos. Todos os personagens tem as seis emocoes com rosto proprio (Razumikhin ja tinha), e Raskolnikov ganhou medo, panico, vertigem, paranoia, exaustao e choro para as noites.
* **Visual de epoca (ornament.py, old_photo.py):** botoes de couro e latao, molduras ornamentadas, barras em tubo, diario com texto nas linhas do papel e foto presa por clipe, dossie com medalhao no oval pintado, objetos sem sombra branca.
* **Trilha (dynamic_audio.py, data/music.json):** cinco gravacoes novas (Borodin, Chopin, Beethoven e Mussorgsky), listas por lugar, quatro camadas de ambiente e dez efeitos. Creditos em assets/audio/CREDITOS.md.
* **Correcao:** a cena do machado aparecia tambem na escadaria.

## Patch 032 (2026-12-25) - Partida Jogavel do Comeco ao Fim, Retratos Vivos & Tres Finais
* **Personagens:** Dunia e Pulqueria usam os proprios retratos (antes aparecia o de Rodion), so entram a partir do dia 2, e o vinculo delas voltou a contar. Nomes em portugues na interface. Recorte limpo em todos os retratos: sem moldura branca, sem furos no xale e sem o fundo branco do oficial Volkov (portrait_cut.py).
* **Dialogo (dialogue_flow.py, dialogue_view.py, data/dialogue_beats.json):** opcoes sempre presentes e sem repetir na mesma conversa, saudacoes que variam, falas escritas por personagem quando a IA falha ou se repete, resposta da IA aplicada so na thread principal.
* **IA (lm_studio.py):** escolhe sozinha o modelo (o que ja estiver carregado, senao o menor instalado), resposta em formato fixo, deteccao de repeticao com nova tentativa, e tom duro so quando o texto tem sinal disso.
* **Peso das falas (impact.py):** diante de Porfiri, Ilia e Volkov a redencao so sobe com culpa ou suplica. Vinculo sobe cada vez mais devagar e cai com hostilidade. Fala digitada vale 1,5x. Tracos acima de 80% mudam as contas. Confissao digitada tem consequencia.
* **Finais:** confissao publica (praca, delegacia ou com Sonia, a partir do dia 3), pacto com Porfiri e captura, todos com confirmacao e tela propria (story_view.py).
* **Exploracao:** pistas e objetos reposicionados onde a pintura e a dica dizem (data/clues.json, data/item_spots.json), lupa que amplia, predio da usuraria com cenario proprio, quarto de Svidrigailov acessivel.
* **Tempo e viagem:** viajar de madrugada vira o dia, o mapa avisa antes, e os eventos dos dias 2 a 7 foram refeitos em data/day_events.json (o modulo day_events.py nao existia mais).
* **Imersao (scene_fx.py, portrait_fx.py, hud_fx.py):** luz por periodo, velas tremulas, poeira, chuva, neblina, fumaca, febre com batimento, respiracao e troca de emocao nos retratos, passagem entre lugares e cartela do amanhecer.
* **Save:** guarda pistas e conversas, copia o jogo anterior em slot1_anterior.json ao comecar outro, migra saves antigos e nao quebra com arquivo danificado ou ocupado. build.bat preserva os saves do executavel.

## Patch 031 (2026-12-23) - Trilha Classica Dinamica, Dialogo Limpo & Exploracao Recompensadora
* **Trilha Sonora Classica Dinamica (src/dynamic_audio.py, ssets/audio/*.ogg):** 7 composicoes classicas em dominio publico (Chopin, Mussorgsky, Beethoven, Tchaikovsky e Bach) alternando com crossfade conforme cena, turno e tensao.
* **Dialogos & Retratos (src/lm_studio.py, src/dialogue_view.py):** Limpeza total de tags internas na resposta da IA, preservacao da saudacao inicial, opcoes na voz de Raskolnikov e suavizacao das bordas dos retratos.
* **Investigacao Recompensadora (src/search_clues.py, src/search_view.py, src/modal_events.py, src/achievements.py):** Remocao da penalidade ao clicar no vazio, rublos e pistas em todos os 14 cenarios, dicas direcionais, bonus de rapidez (15s) e 2 novas conquistas (Olhar Agucado e Arquivo de Petersburgo).

# Patch Notes - Crime and Punishment

## Patch 024 (RPG Psicológico, Testes de Perícia, Carteira de Rublos, Cronologia da Sônia & Eventos por Dia)
* **Voz do Protagonista & Estabilidade de Cena (`src/lm_studio.py`, `src/game_actions.py`, `src/dialogue_view.py`):** Regra estrita exigindo que as 3 opções sugeridas sejam falas em 1ª pessoa de Raskólnikov respondendo ao NPC, remoção de prefixos indevidos e congelamento da passagem de período durante diálogos para que os demais NPCs do local não sumam nem reapareçam no meio da conversa.
* **Cronologia Canônica da Sônia (`src/canon_tracker.py`, `data/dialogue_prompts.json`, `data/characters_pt.json`):** Sônia Marmeládova agora respeita os arcos do romance (Dias 1–2: conhecida tímida sem saber do crime; Dias 3–4: fé e leitura de Lázaro sem saber quem é o assassino; Dias 5–7: confissão e chamado à praça).
* **Balanceamento de Suspeita, Redenção 100% & Espectros `>= 80%` (`src/game_state.py`, `src/game_actions.py`, `src/profile_view.py`, `i18n/*.json`):** Teto de suspeita por turno (`-8` a `+8`) impedindo game over súbito na 1ª conversa com Porfíri; Redenção `>= 70%` amortece suspeita (`-3`) e em `100%` reduz `-15%` suspeita e libera **Confissão Voluntária** diante de Sônia, Porfíri ou Ilya; os 5 espectros (`Orgulho`, `Racionalismo`, `Empatia`, `Culpa`, `Paranoia`) ganham efeitos mecânicos ativos em `>= 80%` documentados diretamente na aba **Psique** do Dossiê.
* **Testes de Perícia, Peso Autoral & Carteira de Rublos (`src/rpg_checks.py`, `src/inventory_view.py`, `src/modal_events.py`, `src/save_system.py`):** Testes de perícia ativos nos diálogos com chance (`%`) e ganho de traço visíveis nas tags; falas escritas pelo jogador têm peso ampliado (`+15% Psique | 1.5x Impacto`); carteira inicial de `15 Rublos` com ações na mochila (**Dar Esmola `-5 Rublos`** e **Chá & Remédio `-2 Rublos`**).
* **Eventos Dramáticos por Dia 2 a 7 (`src/day_events.py`, `src/event_handlers.py`):** Eventos automáticos ao amanhecer de cada dia (chegada de Pulchéria e Dúnia no Dia 2, intimação da delegacia no Dia 3, chamado de Sônia no Dia 4, sombra de Svidrigáilov no Dia 5, ultimato de Porfíri no Dia 6 e último amanhecer no Dia 7).

﻿## Patch 023 (Menu Cinematográfico, Bifurcação na Porta, Itens Únicos, ABNT2 & Viagem Direta)
* **Menu Principal Cinematográfico (`src/menu_view.py`, `src/water_fx.py`, `src/menu_events.py`):** Remoção da caixa preta lateral em favor de degradê transparente com texto flutuante, botão `NOVO JOGO` no topo, `CARREGAR JOGO` sempre visível com resumo do save e auto-save, além de chuva fina, brilho oscilante no lampião e reflexos líquidos suaves na água do canal.
* **Escolha Inicial na Porta (`src/intro_view.py`, `src/menu_events.py`):** No 4º ato da introdução, o jogador decide entre **destrancar a porta para Razumikhin** (`+10% Empatia`, caminho canônico) ou **manter a porta trancada em silêncio** (`+12% Paranoia`, `+10% Orgulho`, caminho do isolamento).
* **Itens Únicos & Bloqueio de Farm Infinito (`src/game_state.py`, `src/search_view.py`, `src/save_system.py`):** Rastreamento persistente de `collected_items` (impedindo duplicatas no mapa e na mochila) e `used_items` (impedindo ganho infinito de suspeita ou redenção ao reutilizar o mesmo objeto).
* **Viagem Direta Estilo Flight Path (`src/map_view.py`, `src/modal_events.py`, `src/game_renderer.py`):** Separação dos pinos `Garret` e `Stairwell`, rotas bidirecionais corrigidas e possibilidade de viajar diretamente para qualquer local já descoberto do mapa gastando `+0`, `+1` ou `+2` períodos conforme a distância.
* **Teclado ABNT2 & Toast Reposicionado (`src/event_handlers.py`, `src/game_renderer.py`):** Uso de `pygame.TEXTINPUT` com filtro de dead keys (corrigindo acentos duplicados como `N~ão`) e reposicionamento do toast de notificações para o canto inferior direito.

## Patch 022 (Diálogos Ramificados Finitos, Regra dos 7 Dias, Alinhamento Canônico & Sheets de Pulchéria/Dúnia)
* Opções dinâmicas de fala por turno, fôlego `4 -> 7` turnos, separação entre `Aguardar próximo período` e `Dormir até amanhã` (janela dramática de 7 dias com chegada de Pulchéria e Dúnia no Dia 2), rastreador canônico e sheets 2x2 de Pulchéria e Dúnia.

## Patch 025 (2026-12-23) - Polimento Editorial, Dossie Completo & Build Standalone (.exe)
* **Build Standalone (CrimeAndPunishment.exe):** Compilacao via PyInstaller (--onedir --windowed) validada sem erros, com persistencia de saves/, logs/, settings.json e livros .html na pasta raiz do executavel.
* **Mapa & Cenarios:** Correcao de precedencia entre Stairwell e Garret em SCENES e COORDS (separando pinos e cenarios) e localizacao completa dos 14 locais de Sao Petersburgo para PT.
* **HUD, Rublos & Hotkeys:** Exibicao explicita dos atalhos [I], [P] e [J] nos botoes superiores, badge dedicado de Rublos com asset item_coin.png na HUD e na Mochila, e traducao dos nomes dos itens.
* **Diario & Toast:** Ajuste fino de margens internas nas duas paginas do livro, traducao das entradas cronologicas e protecao contra vazamento de texto longo nas notificacoes toast.
* **Dossie Psicologico & Pericias Ocultas:** Inclusao do guia mecanico dos 5 tracos psicologicos, exibicao das 4 pericias ocultas (Academia, Persuasao, Observacao, Ruas +8%/nv), indice de Fidelidade ao Romance, status de Confissao Publica e navegacao completa pelos 9 NPCs e 14 locais.
* **Dialogos & Retratos Secundarios:** Correcao da passagem de state em DialogueView.draw e aplicacao de tint emocional sutil (BLEND_RGBA_MULT) nos retratos dos personagens secundarios.
## Patch 026 (2026-12-23) - Rastreamento de NPCs no Mapa, Botao MAPA [M] & HUD Limpa
* **Rastreamento de Personagens Conhecidos no Mapa:** Exibicao de medalhoes circulares com retratos nos pinos do mapa e lista de personagens presentes no turno atual no painel lateral (map_view.py), respeitando descoberta (met_npcs) e discricao investigativa para Porfiry e Svidrigailov.
* **Botao MAPA [M] & Atalhos Globais:** Inclusao do botao MAPA [M] na barra superior e suporte as teclas M, I, P, J para abrir/alternar rapidamente cada tela.
* **HUD Limpa & Hotkey F2 de Idioma:** Remocao do botao redundante de idioma da barra superior (ja disponivel em Opcoes via ESC), mantendo a tecla F2 como atalho rapido de troca PT/EN para testes.
Patch 027 (2026-12-23) - Vinculos Narrativos, Reacoes Adaptativas & Final Alternativo de Porfiry

• Reacoes Adaptativas por Nivel de Vinculo: Injecao dinamica do estado de relacionamento (Aliado Devotado, Cordial, Cauteloso, Hostil) nos prompts de dialogo (canon_tracker.py / lm_studio.py), modulando a postura de cada NPC conforme a confianca e suspeita acumuladas.
• Vinculo com Sonya Marmeladova (fam >= 70%): Reduz o limiar necessario para desbloquear a Confissao Voluntaria (Redencao >= 60% e Culpa >= 60% com Orgulho <= 85%).
• 3o Final Alternativo — O Pacto Silencioso (porfiry_pact): Alcancar alta confianca com Porfiry Petrovich (fam >= 75% e susp <= 45%) desbloqueia um desfecho exclusivo em que o juiz arquiva o processo por falta de provas materiais, deixando Raskolnikov impune perante a lei mas condenado a propria consciencia, com epilogo dedicado na tela final e no livro HTML exportado.
Patch 028 (2026-12-23) - Mural de Conquistas & Rastreamento dos 3 Finais

• Botao CONQUISTAS no Menu Principal: Novo item no menu inicial mostrando o progresso global (X/9) e abrindo a grade visual de conquistas (achievements_view.py).
• Silhuetas Bloqueadas & Finais Ocultos: Cartoes sombreados para conquistas ainda nao alcancadas (ocultando o nome dos 3 finais secretos ate o desbloqueio) e cartoes dourados acesos com data de registro para conquistas liberadas.
• Persistencia & Desbloqueio em Tempo Real: Salvo em saves/achievements.json (com retrocompatibilidade para contos ja arquivados em saves/books/) e notificacoes douradas em jogo ao alcancar marcos de vinculo, itens ou desfechos.
## Patch 029 (2026-12-23) - Mecanicas Contextuais do Machado & Interacoes Descobertas
* **Descarte da Arma no Canal / Patio:** Usar o machado na Ponte Voznesensky ou no Patio Tranquilo descarta a prova material nas aguas escuras (-20% Suspeita, +10% Paranoia).
* **Prova Material em Dialogo:** Revelar o machado diante de Sonya desbloqueia confissao intima e redencao (+25% Confianca, +20% Culpa); diante de Porfiry com pacto ativo sela a impunidade legal (porfiry_pact); diante de Ilya ou Porfiry sem pacto precipita a confissao publica.
* **Confronto Psicologico:** Empunhar o machado nos demais locais eleva +15% Culpa, +15% Orgulho e +10% Suspeita, acelerando rotas extremas de personalidade sem entregar spoilers na interface.
Patch 030 (2026-12-23) - Exploracao Investigativa, Pistas de Lore & Falsos Positivos nos 14 Cenarios

• Catalogo de Pistas Ambientais (search_clues.py): Todos os 14 cenarios de Sao Petersburgo passam a contar com pontos de interesse interativos divididos entre Pistas de Lore/Imersao (detalhes literarios registrados na cronica com pequenos ganhos psicologicos) e Falsos Positivos/Riscos (tabuas que rangem, campainhas e olhares suspeitos que elevam Suspeita ou Paranoia).
• Traducao das Pistas & Fluxo Continuo: Nomes dos itens exibidos em portugues na lista de pistas e possibilidade de examinar multiplas pistas de lore sem fechar a lupa a cada clique.
Patch 030 (2026-12-23) - Exploracao Investigativa, Pistas de Lore & Falsos Positivos nos 14 Cenarios

• Catalogo de Pistas Ambientais (search_clues.py): Todos os 14 cenarios de Sao Petersburgo passam a contar com pontos de interesse interativos divididos entre Pistas de Lore/Imersao (detalhes literarios registrados na cronica com pequenos ganhos psicologicos) e Falsos Positivos/Riscos (tabuas que rangem, campainhas e olhares suspeitos que elevam Suspeita ou Paranoia).
• Traducao das Pistas & Fluxo Continuo: Nomes dos itens exibidos em portugues na lista de pistas e possibilidade de examinar multiplas pistas de lore sem fechar a lupa a cada clique.
Patch 030 (2026-12-23) - Investigacao Oculta nos 14 Cenarios, Armadilhas & Penalidade por Cliques Vazios

• Pistas de Lore & Armadilhas nos 14 Cenarios (search_clues.py): Cada local de Sao Petersburgo ganha vestigios ambientais de imersao e falsos positivos barulhentos que elevam Suspeita ou Paranoia.
• Busca Cega sem Dicas de Bandeja (search_view.py): Remocao do botao de dica e do brilho automatico da lupa; o jogador precisa observar a cena e clicar nos pontos suspeitos.
• Penalidade por Cliques no Vazio (modal_events.py): Clicar em areas vazias durante a busca provoca sobressalto e aumenta +2% Paranoia.
## Patch 030 (2026-12-23) - Investigacao Oculta nos 14 Cenarios, Armadilhas & Penalidade por Cliques Vazios
* **Pistas de Lore & Armadilhas nos 14 Cenarios (`search_clues.py`):** Cada local de Sao Petersburgo ganha vestigios ambientais de imersao e falsos positivos barulhentos que elevam Suspeita ou Paranoia.
* **Busca Cega sem Dicas de Bandeja (`search_view.py`):** Remocao do botao de dica e do brilho automatico da lupa; o jogador precisa observar a cena e clicar nos pontos suspeitos.
* **Penalidade por Cliques no Vazio (`modal_events.py`):** Clicar em areas vazias durante a busca provoca sobressalto e aumenta **`+2% Paranoia`**.