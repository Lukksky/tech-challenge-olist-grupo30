"""Gera e executa o notebook de análise exploratória (notebooks/01_analise_exploratoria.ipynb)."""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

AQUI = Path(__file__).resolve().parent
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
    md("# Olist Intelligent Marketplace · Análise exploratória\n\n"
       "Tech Challenge Fase 2 · Grupo 30 · FIAP Pós Tech Agentes de IA\n\n"
       "Este notebook mostra, passo a passo, como chegamos a cada número do diagnóstico do relatório executivo. "
       "As funções ficam em `src/olist.py`, para que o mesmo cálculo seja usado pelo notebook, pelos scripts e pelos gráficos."),
    code("import sys, json, warnings\nwarnings.filterwarnings('ignore')\nsys.path.insert(0, '../src')\n"
         "import pandas as pd\nimport olist as o\npd.set_option('display.float_format', lambda x: f'{x:,.2f}')"),
    md("## 1. Carga e qualidade dos dados\nOs 8 CSVs do Kaggle são lidos de `data/raw/`. A tabela mostra linhas, chaves duplicadas e células nulas."),
    code("t = o.carregar()\no.checar_qualidade(t)"),
    md("## 2. Tratamento: escala monetária\nNa planilha usada pelo grupo, preço, frete e pagamento vieram multiplicados por 100. "
       "A função detecta isso pela mediana do preço e corrige. Nos CSVs originais do Kaggle a correção não é aplicada."),
    code("print('Mediana do preço antes:', t['items']['price'].median())\n"
         "print(o.corrigir_escala_monetaria(t))\nprint('Mediana do preço depois:', t['items']['price'].median())"),
    md("## 3. Bases analíticas\nUma linha por pedido (datas, atraso, valores, nota, cliente e vendedor) e uma linha por vendedor."),
    code("p = o.base_pedidos(t)\nv = o.base_vendedores(t, p)\n"
         "p[['order_id','order_status','customer_state','valor_itens','nota','dias_atraso','atrasado','dias_ate_postagem','dias_transporte']].head()"),
    md("## 4. Indicadores principais do relatório"),
    code("r = o.indicadores(t, p, v)\npd.Series({k: x for k, x in r.items() if not isinstance(x, dict)}).to_frame('valor')"),
    md("## 5. Entrega: atraso e nota\nAtraso = pedido entregue depois da data estimada pela Olist."),
    code("e = p[p['entregue']].copy()\ne['faixa'] = e['dias_atraso'].map(o.faixa_atraso)\n"
         "e.groupby('faixa').agg(pedidos=('order_id','count'), nota_media=('nota','mean'), pct_notas_1_2=('nota_baixa','mean'))"),
    code("uf = e.groupby('customer_state').agg(pedidos=('order_id','count'), pct_atraso=('atrasado','mean'), dias_reais=('dias_reais','mean'))\n"
         "uf[uf['pedidos']>=300].sort_values('pct_atraso', ascending=False).head(10)"),
    code("e.groupby(e['atrasado'].map({True:'Atrasados', False:'No prazo'}))[['dias_ate_postagem','dias_transporte']].median()"),
    md("## 6. Voz do cliente: temas dos comentários negativos\nClassificação por palavras-chave (regex) nos comentários de notas 1 e 2. Um comentário pode ter mais de um tema."),
    code("rv = t['reviews']\nneg = rv[(rv['review_score']<=2) & (rv['review_comment_message'].fillna('').str.strip()!='')]\n"
         "temas = o.classificar_temas(neg['review_comment_title'].fillna('') + ' ' + neg['review_comment_message'].fillna(''))\n"
         "print(len(neg), 'comentários negativos')\n(temas.mean()*100).sort_values(ascending=False).round(1)"),
    md("## 7. Retenção: recompra por nota do primeiro pedido"),
    code("o.recompra_por_nota(p)"),
    md("## 8. Vendedores: concentração e Health Score\nO Health Score usa a fórmula do prompt do Agente de Suporte de Venda (critério proposto pelo grupo)."),
    code("rel = v[v['pedidos_entregues']>=30].copy()\nrel['score'] = o.health_score(rel)\nrel['semaforo'] = rel['score'].map(o.semaforo)\n"
         "rel['semaforo'].value_counts()"),
    code("rel.sort_values('score')[['seller_id','seller_state','pedidos_entregues','pct_postagem_fora','pct_atraso','nota_media','pct_notas_1_2','score','semaforo']].head(10)"),
    md("## 9. Hipóteses de impacto\n- Reduzir 25% dos atrasos: atrasados × 25% × (diferença de notas 1 e 2 entre atrasados e pontuais).\n"
       "- +1 p.p. de recompra: clientes únicos × 1% × ticket médio."),
    code("print(f\"Avaliações negativas evitadas: {r['impacto_avaliacoes_negativas_evitadas']:.0f}\")\n"
         "print(f\"+1 p.p. de recompra: {r['impacto_1pp_recompra_clientes']:.0f} clientes e R$ {r['impacto_1pp_recompra_receita']:,.0f} por ciclo\")"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(AQUI)}}).execute()
nbf.write(nb, AQUI / "01_analise_exploratoria.ipynb")
print("notebook gerado")
