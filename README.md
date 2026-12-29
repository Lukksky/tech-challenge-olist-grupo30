# Olist Intelligent Marketplace · Agentes de IA

**Tech Challenge · FIAP Pós Tech Agentes de IA · Grupo 30**

Anderson da Silva Santos · Diego Luiz Rios de Almeida · Juan Lira Estevão · Lucas Silva Matos · Rui Pedro Alves de Oliveira

Este repositório reúne as análises, os scripts e a documentação que sustentam o relatório executivo do grupo. O objetivo é **rastreabilidade**: qualquer número do relatório pode ser refeito a partir dos dados públicos da Olist, seguindo os passos daqui.

## Pergunta de cada fase

| Fase | Pergunta | Entregas |
|---|---|---|
| 1 | Como a Olist pode usar IA Generativa e Agentes de IA para melhorar sua operação e seus indicadores? | Diagnóstico, mapa de agentes, arquitetura conceitual, prompts |
| 2 | Como os agentes vão interagir com usuários, dados e processos para gerar valor real ao negócio? | Casos de uso, jornadas dos agentes, pipeline de dados, prompts com exemplos |

## Principais achados (gerados por `src/executar_analise.py`)

| Achado | Valor | Onde é calculado |
|---|---|---|
| Pedidos entregues com atraso | 7.826 (8,1%) | `olist.indicadores` → `pct_atraso` |
| Nota no prazo x atrasado | 4,29 x 2,57 | `nota_no_prazo`, `nota_atrasado` |
| Mediana de transporte (atrasados x pontuais) | 23,9 x 6,9 dias | `mediana_dias_transporte_*` |
| Comentários negativos (notas 1 e 2) | 10.890, 43% citam atraso | `olist.classificar_temas` |
| Clientes que compram de novo | 3,1% de 96.096 | `pct_recompra` |
| Concentração de vendas | 10% dos vendedores = 67,6% | `pct_gmv_top10_vendedores` |
| Health Score (621 vendedores com 30+ entregas) | 5 vermelho, 62 amarelo, 554 verde | `olist.health_score` |
| Impacto de reduzir 25% dos atrasos (hipótese) | ~855 avaliações negativas a menos | `impacto_avaliacoes_negativas_evitadas` |

O arquivo `outputs/indicadores.json` traz todos os valores com mais casas decimais.

## Estrutura

```
├── data/
│   ├── raw/                 # CSVs do Kaggle (não versionados, ver data/README.md)
│   └── processed/           # bases analíticas geradas pelo script (não versionadas)
├── src/
│   ├── olist.py             # carga, tratamento, bases analíticas e indicadores
│   ├── graficos.py          # gráficos do relatório
│   └── executar_analise.py  # executa tudo de ponta a ponta
├── notebooks/
│   ├── 01_analise_exploratoria.ipynb   # passo a passo com resultados
│   └── gerar_notebook.py               # recria e executa o notebook
├── outputs/
│   ├── indicadores.json     # todos os números do relatório
│   ├── tabelas/             # tabelas intermediárias (qualidade, temas, UFs, vendedores)
│   ├── figuras/             # gráficos usados no relatório
│   └── amostras_agentes/    # recortes reais usados nos exemplos de interação e na Fase 3
└── docs/
    ├── casos_de_uso.md            # os 4 agentes no formato da Fase 2 (itens a a f)
    ├── jornadas_dos_agentes.md    # fluxos em Mermaid (editáveis) e em imagem
    ├── exemplos_de_interacao.md   # entradas reais e respostas esperadas
    ├── pipeline_de_dados.md       # fontes, ingestão, camadas, frequência e governança
    ├── prompts/                   # prompt de cada agente
    └── arquitetura/               # mapa de agentes, arquitetura e pipeline em imagem
```

## Como reproduzir

1. Instale as dependências: `pip install -r requirements.txt`
2. Baixe o dataset em <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce> e coloque os CSVs em `data/raw/` (detalhes em `data/README.md`).
3. Rode: `python src/executar_analise.py` (cerca de 10 segundos).
4. Opcional: `python notebooks/gerar_notebook.py` para refazer o notebook com os resultados.

## Linha de raciocínio

1. **Carga e qualidade:** leitura dos 8 CSVs e checagem de linhas, chaves duplicadas e nulos (`outputs/tabelas/01_qualidade.csv`).
2. **Tratamento:** na planilha usada pelo grupo, preço, frete e pagamento estavam multiplicados por 100. A função `corrigir_escala_monetaria` detecta isso pela mediana do preço e corrige; nos CSVs originais do Kaggle nada é alterado.
3. **Bases analíticas:** uma linha por pedido e uma por vendedor, com as definições de atraso, postagem fora do prazo e nota por pedido.
4. **Indicadores e hipóteses de impacto:** todos os números do relatório.
5. **Texto dos clientes:** classificação dos comentários negativos em seis temas por palavras-chave.
6. **Gráficos e amostras:** figuras do relatório e recortes reais que viram entrada dos agentes.

## Definições

- **Atraso:** pedido entregue (`delivered`, com data de entrega) depois da data estimada pela Olist.
- **Nota por pedido:** média das avaliações do pedido (0,6% têm mais de uma). Notas 1 e 2 são negativas.
- **Recompra:** cliente único (`customer_unique_id`) com mais de um pedido no período.
- **Health Score:** `0,30 × (100 − despacho fora do prazo %) + 0,20 × (100 − entregas atrasadas %) + 0,25 × [25 × (nota − 1)] + 0,25 × (100 − notas 1 e 2 %)`. Critério proposto pelo grupo, não oficial da Olist.

## Limitações

Dados de 2016 a 2018, anonimizados, sem informações de atendimento, rastreio, custos ou marketing. A classificação de temas por palavras-chave é uma estimativa. As metas e os impactos são hipóteses do grupo, a validar com dados atuais.

## Licença dos dados

Dataset público disponibilizado pela Olist no Kaggle sob licença CC BY-NC-SA 4.0.
