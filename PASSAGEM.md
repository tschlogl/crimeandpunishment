# Passagem de Bastão - Estado Atual & Próximo Passo (Patch 025)

## Estado Atual (Patch 024 Concluído, Comitado e Sincronizado no GitHub)
* **Arquitetura Modular (`src/` com 31 arquivos, todos <= 120 linhas):** Máximo atual de 94 linhas (`dialogue_view.py`), compilado limpo com `py_compile`.
* **Diálogos, Sônia & Estabilidade de Cena:** Opções sugeridas estritamente na voz de Raskólnikov; NPCs presentes na sala permanecem estáveis durante conversas; Sônia segue a cronologia canônica (Dias 1–2, 3–4, 5–7).
* **RPG Psicológico, Testes de Perícia & Rublos:** Testes de perícia ativos nos diálogos (`src/rpg_checks.py`), bônus para falas autorais (`+15% Psique | 1.5x Impacto`), bônus mecânicos nos 5 espectros em `>= 80%` documentados no Dossiê, Redenção `100%` liberando Confissão Voluntária, carteira de `15 Rublos` na mochila (`Dar Esmola` e `Chá & Remédio`) e eventos automáticos dos Dias 2 a 7 (`src/day_events.py`).

## Próximos Passos Sugeridos para a Nova Conversa (Patch 025)
1. **Empacotamento Final (`build.bat`):** Gerar e testar o executável standalone `dist\CrimeAndPunishment\CrimeAndPunishment.exe` com PyInstaller, garantindo inclusão de `assets/`, `data/` e `i18n/`.
2. **Expression Sheets Secundários (`katerina`, `svidrigailov`, `ilya`, `volkov`):** Expandir sprites expressivos 2x2 para os personagens secundários caso deseje enriquecer ainda mais os diálogos.
3. **Playtest Completo & Polimento Final:** Rodar uma partida completa até o desfecho (Confissão Pública e Captura) no `.exe` final e validar exportação HTML do conto.
