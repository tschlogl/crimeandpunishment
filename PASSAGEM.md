# Passagem de Bastão - Estado Atual & Próximo Passo (Patch 022)

## Estado Atual (Patch 021 Concluído e Comitado)
* Todo o sistema de **Manuscrito Literário / Contos Registrados**, **Epílogo Interativo**, **Dossiê de 3 Abas (`Psique`, `Pessoas`, `Locais`)**, **Mapa Cartográfico de São Petersburgo**, **Mochila de Couro**, **Lupa Point & Click** e **Trava Anti-Spoiler da Linha do Tempo** está funcional, bilíngue (`en`/`pt`) e modular (`<= 120` linhas por arquivo).

## Próximo Passo Planejado (Patch 022: Diálogos Ramificados Finitos, Saída Real do NPC & Alinhamento Canônico)
1. **Opções de Fala Dinâmicas por Turno (`src/lm_studio.py` + `src/dialogue_view.py`):**
   * Substituir as 3 opções fixas por **3 sugestões dinâmicas geradas pela LLM a cada resposta** (`<<OPTS:fala1 [TOM]|fala2 [TOM]|fala3 [TOM]>>`), reagindo ao rumo atual da conversa.
2. **Orçamento de Turnos da Conversa & Partida Real do NPC (`src/dialogue_view.py` + `src/game_actions.py` + `src/game_state.py`):**
   * Evitar ciclos infinitos limitando a conversa a **4 turnos** via sugestões prontas (estendendo até **7 turnos** quando o jogador digitar mensagens livres), ou encerrando antes se a suspeita/irritação do NPC atingir o limite.
   * Ao encerrar por limite/despedida, o NPC faz uma fala final, sai do local (`state.departed_npcs` para o turno atual) e retorna à exploração registrando o evento no diário.
3. **Métrica de Alinhamento Canônico com o Romance (`src/game_state.py` + `src/dossier_rel.py` + `src/manuscript.py`):**
   * Medir marcos da jornada frente aos acontecimentos reais de *Crime e Castigo* (0–100% de fidelidade canônica vs. destino divergente) e exibir no Dossiê e no Epílogo do livro.
