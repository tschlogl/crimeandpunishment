# Patch Notes - Crime and Punishment

## Patch 022 (Diálogos Ramificados Finitos, Passagem Dinâmica de Tempo, Alinhamento Canônico & Sheets de Pulchéria/Dúnia)
* **Diálogos Ramificados & Finitos (`src/lm_studio.py`, `src/dialogue_view.py`, `src/game_actions.py`, `src/event_handlers.py`):** A cada resposta do NPC, a LLM gera 3 novas opções de fala contextuais (`<<OPTS:...>>`) com filtro anti-placeholder e limpeza de tags de tom. O fôlego da conversa dura 4 turnos via sugestões prontas (estendendo até 7 turnos com falas digitadas).
* **Passagem Orgânica do Tempo & Saída Real de NPCs (`src/game_state.py`, `src/game_actions.py`, `src/exploration_view.py`):** A cada 2 falas no diálogo, o relógio avança automaticamente (`08:30 Manhã` → `14:15 Tarde` → `19:40 Entardecer` → `23:50 Noite`), exibindo hora, clima e temperatura no HUD superior e fazendo os personagens entrarem e saírem conforme suas agendas reais (`departed_npcs`).
* **Alinhamento Canônico com o Romance (`src/canon_tracker.py`, `src/dossier_rel.py`, `src/game_renderer.py`):** Novo rastreador de marcos narrativos frente à obra original de Dostoiévski (`0–100%` de Fidelidade Canônica vs. Destino Alternativo) exibido na aba **Locais** do Dossiê e no **Epílogo**.
* **Expression Sheets de Pulchéria & Dúnia:** Recorte transparente automático dos sheets 2x2 para `pulcheria` (`neutro`, `preocupado`, `triste`, `aliviado`) e `dunya` (`neutro`, `raiva`, `preocupado`, `aliviado`).

## Patch 021 (Manuscrito Literário, Dossiê 3 Abas, Mapa de São Petersburgo & Lupa Point & Click)
* Estante de Contos Registrados, exportação HTML, Dossiê de 3 abas (`Psique`, `Pessoas`, `Locais`), Mapa histórico de São Petersburgo com desbloqueio progressivo e mini-game de investigação Point & Click / Hidden Object.
