# Contexto do Projeto - Crime and Punishment (RPG Psicológico / Visual Novel)

* **Engine & Stack:** Python 3.12 + `pygame-ce` (`1280x720` interno) + **LM Studio Local** (`http://localhost:1234/v1/chat/completions`, `'model': 'local-model'`).
* **Repositório Remoto:** `https://github.com` (branch `main`).
* **Regra Estrita de Arquitetura:** Todos os arquivos `.py` em `src/` devem permanecer estritamente **`<= 120` linhas** e com responsabilidades isoladas.
* **Módulos Atuais em `src/` (31 arquivos):**
  * `main.py`, `game_actions.py`, `game_renderer.py`, `event_handlers.py`, `modal_events.py`, `menu_events.py` (loop, renderização, ações, balanceamento de diálogo e roteamento modular de eventos).
  * `game_state.py`, `save_system.py`, `settings_manager.py`, `i18n.py`, `resources.py`, `telemetry.py`, `canon_tracker.py`, `day_events.py`, `rpg_checks.py` (estado, rublos, testes de perícia, eventos dos dias 2–7, cronologia da Sônia, persistência e localização `en`/`pt`).
  * `menu_view.py`, `water_fx.py`, `intro_view.py`, `exploration_view.py`, `dialogue_view.py`, `inventory_view.py`, `search_view.py`, `map_view.py`, `profile_view.py`, `dossier_rel.py`, `journal_view.py`, `books_view.py`, `options_view.py`, `modal_view.py`, `ui_widgets.py` (telas, HUD de RPG, shaders atmosféricos e componentes visuais).
  * `lm_studio.py`, `manuscript.py` (integração assíncrona com LLM local, fala em 1ª pessoa, classificação de tom autoral e geração/exportação literária de contos).
