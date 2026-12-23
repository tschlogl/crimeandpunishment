# PASSAGEM DE BASTAO - CRIME AND PUNISHMENT (RPG / VISUAL NOVEL)

## 1. ESTADO ATUAL (PATCH 030 CONCLUIDO)
* **Repositorio:** `https://github.com` (branch `main`).
* **Engine & Arquitetura:** Python + Pygame (`1280x720`), 30 modulos em `src/` (maximo 99 linhas por arquivo), bilíngue (`PT` / `EN`), integrado ao LM Studio local com fallback offline deterministico.
* **Executavel Standalone:** `dist\CrimeAndPunishment\CrimeAndPunishment.exe` gerado e validado via PyInstaller (`--onedir --windowed`), com gravacao de `saves/`, `logs/`, `settings.json` e contos `.html` na pasta raiz do executavel.

## 2. ENTREGAS CONCLUIDAS NO PATCH 025
1. **Build Standalone & Persistencia Raiz (`frozen`):** Ajuste de caminhos em `save_system.py`, `settings_manager.py`, `telemetry.py` e `manuscript.py` para gravar ao lado do `.exe` em vez de `_internal/`.
2. **Correcao de Dialogo & Tint Expressivo:** Assinatura `DialogueView.draw(surf, mpos, state=None)` corrigida e modulacao cromatica (`BLEND_RGBA_MULT`) aplicada automaticamente aos personagens secundarios sem sheet 2x2 completo (`katerina`, `svidrigailov`, `ilya`, `volkov`).
3. **Mapa & Cenarios (`Stairwell` vs `Garret`):** Prioridade corrigida em `SCENES` e `COORDS` para que `Stairwell` nao colida com `Garret`, com coordenadas separadas e nomes localizados em `PT`.
4. **HUD, Rublos & Atalhos Visiveis:** Atalhos `[I]`, `[P]` e `[J]` exibidos nos botoes da barra superior; medalhao dedicado de **Rublos** com o icone real `item_coin.png` na HUD e na Mochila; nomes de itens localizados em `PT`.
5. **Diario, Dossie & Toast:** Margens internas do livro ajustadas (longe da fita vermelha), entradas traduzidas em `PT`, toast de exportacao sem vazamento lateral, e Dossie (`ProfileView` / `dossier_rel.py`) exibindo o guia mecanico dos 5 atributos, as 4 pericias ocultas (`+8%/nv`), Fidelidade ao Romance, Condicao de Confissao Publica e rolagem completa dos 9 personagens e 14 locais.

## 3. COMO RETOMAR EM UMA NOVA CONVERSA
1. Compartilhe `CONTEXTO.md`, `PASSAGEM.md` e `patchnotes.md`.
2. Digite `"Iniciar Patch 026"` caso deseje expandir novos capitulos, conquistas, trilha sonora dinamica ou empacotamento em instalador (`Inno Setup` / `.zip`).