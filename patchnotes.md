# Patch Notes - Crime and Punishment

## Patch 023 (Menu Cinematográfico, Bifurcação na Porta, Itens Únicos, ABNT2 & Viagem Direta)
* **Menu Principal Cinematográfico (`src/menu_view.py`, `src/water_fx.py`, `src/menu_events.py`):** Remoção da caixa preta lateral em favor de degradê transparente com texto flutuante, botão `NOVO JOGO` no topo, `CARREGAR JOGO` sempre visível com resumo do save e auto-save, além de chuva fina, brilho oscilante no lampião e reflexos líquidos suaves na água do canal.
* **Escolha Inicial na Porta (`src/intro_view.py`, `src/menu_events.py`):** No 4º ato da introdução, o jogador decide entre **destrancar a porta para Razumikhin** (`+10% Empatia`, caminho canônico) ou **manter a porta trancada em silêncio** (`+12% Paranoia`, `+10% Orgulho`, caminho do isolamento).
* **Itens Únicos & Bloqueio de Farm Infinito (`src/game_state.py`, `src/search_view.py`, `src/save_system.py`):** Rastreamento persistente de `collected_items` (impedindo duplicatas no mapa e na mochila) e `used_items` (impedindo ganho infinito de suspeita ou redenção ao reutilizar o mesmo objeto).
* **Viagem Direta Estilo Flight Path (`src/map_view.py`, `src/modal_events.py`, `src/game_renderer.py`):** Separação dos pinos `Garret` e `Stairwell`, rotas bidirecionais corrigidas e possibilidade de viajar diretamente para qualquer local já descoberto do mapa gastando `+0`, `+1` ou `+2` períodos conforme a distância.
* **Teclado ABNT2 & Toast Reposicionado (`src/event_handlers.py`, `src/game_renderer.py`):** Uso de `pygame.TEXTINPUT` com filtro de dead keys (corrigindo acentos duplicados como `N~ão`) e reposicionamento do toast de notificações para o canto inferior direito.

## Patch 022 (Diálogos Ramificados Finitos, Regra dos 7 Dias, Alinhamento Canônico & Sheets de Pulchéria/Dúnia)
* Opções dinâmicas de fala por turno, fôlego `4 -> 7` turnos, separação entre `Aguardar próximo período` e `Dormir até amanhã` (janela dramática de 7 dias com chegada de Pulchéria e Dúnia no Dia 2), rastreador canônico e sheets 2x2 de Pulchéria e Dúnia.
