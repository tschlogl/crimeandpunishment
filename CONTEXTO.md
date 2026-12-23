# Contexto do Projeto - Crime and Punishment (RPG Psicológico / Visual Novel)

* **Engine & Stack:** Python 3.12 + `pygame-ce` (`1280x720` interno) + **LM Studio Local** (`http://localhost:1234/v1/chat/completions`, `'model': 'local-model'`).
* **Repositório Remoto:** `https://github.com` (branch `main`).
* **Regra Estrita de Arquitetura:** Todos os arquivos `.py` em `src/` devem permanecer estritamente **`<= 120` linhas** e com responsabilidades isoladas.
* **Módulos Atuais em `src/` (30 arquivos):**
  * `main.py`, `game_actions.py`, `game_renderer.py`, `event_handlers.py`, `modal_events.py`, `menu_events.py` (loop, renderização, ações, avanço temporal e roteamento modular de eventos).
  * `game_state.py`, `save_system.py`, `settings_manager.py`, `i18n.py`, `resources.py`, `telemetry.py`, `canon_tracker.py` (estado, unicidade de itens, cronologia dos 7 dias, persistência, localização `en`/`pt` e rastreador canônico).
  * `menu_view.py`, `water_fx.py`, `intro_view.py`, `exploration_view.py`, `dialogue_view.py`, `inventory_view.py`, `search_view.py`, `map_view.py`, `profile_view.py`, `dossier_rel.py`, `journal_view.py`, `books_view.py`, `options_view.py`, `modal_view.py`, `ui_widgets.py` (telas, shaders atmosféricos e componentes visuais).
  * `lm_studio.py`, `manuscript.py` (integração assíncrona com LLM local, opções ramificadas, anti-spoiler temporal e geração/exportação literária de contos).
