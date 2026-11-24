# Changelog

## [2.1.0] - 2026-11-05
Sobre o cômputo v1.3.0 (projetos de restauração do ASL na classe 4, precedência ASL > ICMBio > FUNBIO).
### Adicionado
- Tier 4 com a origem "Outros Projetos ASL" (`FONTES_T4`, fonte `ASL_2026`); `Insumos/IN_ASL_2026.gpkg` entra nas fontes do token `PROJ`.
### Alterado
- Refeitas só as UFs com ASL na classe 4 (AC, AM, PA, RO), nas duas versões; validação dessas UFs sem violações; Brasil
  consolidado de novo e passo 5 (FORA) reaplicado. Classe 4: ASL 42.993,5 ha, ICMBio Restauração Ecológica 14.969,4 ha (antes
  32.707,1); OR 138.582,8 ha (-25.069,1); UC -18,3 / -17,6 ha; APP e RL menos de 2 ha. Total 8.610.205,4 ha (vs22q) e
  8.834.443,7 ha (vs2224q); 50.385 e 50.539 feições.
- Removida 1 peça duplicada (14,6 ha, classe 3, AC) em cada versão: as classes 1 a 3 do Total já vinham com o FORA corrigido
  (cômputo v1.2.1) e a peça entrou pela UF refeita e de novo pela UF `FORA` antiga, que não foi refeita (log
  `_logs/5b_duplicadas_fora_classes_1_3.csv`). Numa rodada nacional nova, refazer também a UF `FORA`.

## [2.0.1] - 2026-11-04
### Alterado
- `5_corrigir_fora_bioma_uf.py` (novo): as peças com `Bioma`/`UF` = `FORA` (além do limite IBGE: costa, estuários,
  ilhas e faixa de fronteira; 96 peças / 82,7 ha na vs22q e 90 / 73,2 ha na vs2224q) recebem o bioma e a UF do polígono
  IBGE mais próximo (distância em Albers). Só esses dois campos mudam; área total igual. Aplicado em
  `Planaveg_2026_Categorias_Visualizacao.gpkg` (log `_logs/5_fora_bioma_uf.csv`).

## [2.0.0] - 2026-10-24
Novo esquema de atributos (planilha "Planaveg_2026_total_VS2224_mapeamento_atributos_visualizacao" e respostas de
23/10/2026), sobre o cômputo v1.2.0 (sem os embargos PANGIA, com a FUNBIO na classe 4).
### Adicionado
- `Nome_Abreviado`, `Nome_Detalhado`, `CAR_Condicao`, `PROJ_Categoria`, `UC_Nome`, `UC_Manejo`, `UC_Esfera` e `TI_Nome`.
- `UC_Nome` / `TI_Nome` com todas as UCs / TIs que contêm cada trecho ("; "), por divisão das peças (`rotular`).
- Tier 4 com a origem na hierarquia (ICMBio GEF Terrestre, ICMBio Restauração Ecológica, FUNBIO).
- `dados/TI_nomes_corrigidos_FUNAI20260507.csv`: 194 nomes de TI corrigidos (acentuação corrompida e nomes vazios no
  arquivo da FUNAI).
- Matriz de preenchimento M1 a M8 do esquema novo (`3_validar.py`).
### Alterado
- Flags do próprio tier: `CAR` (3, 9-11), `PROJ` (1, 2, 4, 5), `UC` (7), `TI` (6), `Manguezal` (8); `Sobreposicao`
  continua pela sobreposição em qualquer tier. `AS_` renomeado `AS`.
- Nomes da hierarquia conforme a planilha, com a ortografia corrigida.
- UCs lidas só com `limite = 'uc'` (sem zona de amortecimento), como no cômputo.
- `4_consolidar_brasil.py` grava a área nacional por classe em `_logs/4_area_por_classe_<versão>.csv`.
### Removido
- `computo`, `categoria` e as flags de componente (CAR por situação, APP/RL/AUR por categoria, Recooperar por categoria,
  MonitoRAD, Embargo_PANGIA, GEF_Terrestre, Restauracao_Ecologica, ORR, esferas de UC).

## [1.2.0] - 2026-10-21
### Adicionado
- Subcategoria de PROJ `MonitoRAD` (IBAMA, classe 2 do cômputo v1.0.0), lida de
  `Tier2_MonitoRAD/P2_MonitoRAD_2026.gpkg` (polígonos "Com indício de recuperação" consolidados).
- `completar_colunas`: saídas por UF geradas antes da coluna nova recebem a coluna vazia na
  validação e na consolidação (o MonitoRAD só existe nas 9 UFs da Amazônia Legal, as únicas
  reprocessadas).

## [1.1.0] - 2026-10-15
### Adicionado
- Subcategorias de PROJ `GEF_Terrestre` e `Restauracao_Ecologica` (ICMBio 2026,
  `Insumos/IN_ICMBio_2026.gpkg`), na classe 4 do cômputo.
- Matriz de preenchimento (M1 a M9) aplicada na etapa 2 e validada na etapa 3
  (`3_matriz_*.csv`, `3_matriz_pecas_*.csv`); registro das imputações
  (`2_imputacoes_*.csv`).
- Município e bacia pelo polígono mais próximo onde ficavam vazios.
- Variável `PLANAVEG_C26` para usar um cômputo regerado em outra pasta.

### Alterado
- `Manguezal` deixa de ser subcategoria de PROJ e passa a tema isolado
  (token `MANG` na Sobreposicao).
- `UC` passa a ser o tema (APA, RPPN ou demais UCs); APA e RPPN continuam
  como colunas de detalhe.
- `CAR` inclui `CAR_regularizacao` e APP/RL/AUR; APP/RL/AUR_<situação>
  marca `CAR_<situação>`.
- Flags próprias de cada classe garantidas; subcategoria ou esfera ambígua
  pela fonte mais próxima.

## [1.0.0] - 2026-10
### Produto
- `Planaveg_2026_Categorias_Visualizacao.gpkg` gerado para o Brasil nas duas
  versões da VS (vs22q e vs2224q), 28 UFs, validado.

### Desempenho
- Validação de geometria feita depois de separar os multipolígonos em partes.
- Municípios, bacias e máscaras das flags recortados pela janela da UF e
  subdivididos em quadrantes (> 2.000 vértices).
- Modo em blocos (`--bloco-km`) para UFs grandes; `FORA` em blocos de 200 km.

## [0.2.0] - 2026-09-30
### Adicionado
- Flags de APP/RL/AUR separadas por categoria de imóvel (9 colunas).
- Validação do ES: conservação de área, Albers × geodésica, coerência
  classe × flag.

## [0.1.0] - 2026-09-29
### Adicionado
- `0_inventario_fontes_visualizacao.py`: diagnóstico das fontes.
- Scripts 1 a 4 (checagem, fragmentação/atribuição, validação, consolidação) e
  `viz_comum.py`.
