# Contexto do Projeto - Crime and Punishment (RPG Psicológico / Visual Novel)

* **Engine & Stack:** Python 3.12 + `pygame-ce` (resolução interna `1280x720` com letterbox proporcional) + **LM Studio Local** (`http://localhost:1234/v1/chat/completions`, `'model': 'local-model'`).
* **Identidade Visual:** Realismo sombrio de São Petersburgo (julho de 1866), paletas quentes em madeira, pergaminho e carmim, texturas dedicadas em `assets/images/ui/` (`bg_livro_aberto.png`, `bg_dossie.png`, `bg_mochila.png`) e mapa histórico em `assets/images/cenarios/mapa_sao_petersburgo.png`.
* **Regra Estrita de Arquitetura:** Todos os arquivos `.py` em `src/` devem permanecer estritamente **`<= 120` linhas** e com responsabilidades isoladas.
* **Módulos Atuais em `src/`:**
  * `main.py`, `game_actions.py`, `game_renderer.py`, `event_handlers.py`, `modal_events.py` (loop, renderização, ações e roteamento de eventos).
  * `game_state.py`, `save_system.py`, `settings_manager.py`, `i18n.py`, `resources.py`, `telemetry.py` (estado, persistência, localização `en`/`pt` e cache de mídia).
  * `menu_view.py`, `intro_view.py`, `exploration_view.py`, `dialogue_view.py`, `inventory_view.py`, `search_view.py`, `map_view.py`, `profile_view.py`, `dossier_rel.py`, `journal_view.py`, `books_view.py`, `options_view.py`, `modal_view.py`, `ui_widgets.py` (telas e componentes visuais).
  * `lm_studio.py`, `manuscript.py` (integração assíncrona com LLM local, anti-spoiler temporal e geração/exportação literária de contos).
