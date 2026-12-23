# Passagem de Bastão - Estado Atual & Próximo Passo (Patch 024)

## Estado Atual (Patch 023 Concluído, Comitado e Sincronizado no GitHub)
* **Menu Principal & Efeitos:** Degradê lateral cinematográfico sem caixa preta, `NOVO JOGO` no topo, `CARREGAR JOGO` com auto-save, chuva fina, brilho de lampião e reflexos suaves na água (`src/water_fx.py`).
* **Introdução & Cronologia:** Escolha na porta entre abrir para Razumikhin ou manter trancada (`src/intro_view.py`); Pulchéria e Dúnia chegam em `Pulcheria's Lodging` a partir do Dia 2; janela dramática de 7 dias (`Aguardar próximo período` vs `Dormir até amanhã`).
* **Mecânicas Refinadas:** Itens únicos (`collected_items` + `used_items` contra duplicação e farm infinito), lupa Point & Click (`src/search_view.py`), viagem direta por distância no mapa (`src/map_view.py`) e suporte limpo a acentos ABNT2 (`pygame.TEXTINPUT`).

## Próximos Passos Sugeridos para a Nova Conversa (Patch 024)
1. **Expression Sheets Secundários (`katerina`, `svidrigailov`, `ilya`, `volkov`):** Expandir sprites expressivos para os personagens secundários.
2. **Eventos Narrativos Específicos por Dia (Dias 2 a 7):** Disparar eventos dramáticos automáticos ao amanhecer de cada dia (ex.: intimação da delegacia no Dia 3, encontro decisivo com Sônia no Dia 4, ultimato de Porfíri no Dia 6).
3. **Empacotamento Final (`build.bat`):** Gerar e testar o executável standalone `dist\CrimeAndPunishment\CrimeAndPunishment.exe`.
