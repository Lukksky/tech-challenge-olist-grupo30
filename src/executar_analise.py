"""Executa todo o diagnóstico de ponta a ponta.

Uso:
    python src/executar_analise.py

Etapas (cada uma grava um artefato em outputs/ para rastreabilidade):
    1. Carga dos CSVs do Kaggle e checagem de qualidade      -> outputs/tabelas/01_qualidade.csv
    2. Correção de escala monetária, quando necessária       -> outputs/log_execucao.txt
    3. Bases analíticas por pedido e por vendedor             -> data/processed/*.csv
    4. Indicadores principais do relatório                    -> outputs/indicadores.json
    5. Classificação dos comentários negativos por tema       -> outputs/tabelas/05_temas.csv
    6. Gráficos do relatório                                  -> outputs/figuras/*.png
    7. Amostras de entrada para os agentes (casos de uso)      -> outputs/amostras_agentes/*.csv
"""
from __future__ import annotations

import json
import warnings

import pandas as pd

import graficos as g
import olist as o

warnings.filterwarnings("ignore", category=UserWarning)


def main():
    tab, fig, amo = o.OUTPUTS / "tabelas", o.OUTPUTS / "figuras", o.OUTPUTS / "amostras_agentes"
    for d in (tab, fig, amo, o.PROCESSED):
        d.mkdir(parents=True, exist_ok=True)
    log = []

    # 1-2. carga, qualidade e escala
    t = o.carregar()
    o.checar_qualidade(t).to_csv(tab / "01_qualidade.csv", index=False)
    log += o.corrigir_escala_monetaria(t)

    # 3. bases analíticas
    p = o.base_pedidos(t)
    v = o.base_vendedores(t, p)
    p.to_csv(o.PROCESSED / "base_pedidos.csv", index=False)
    v.to_csv(o.PROCESSED / "base_vendedores.csv", index=False)
    log.append(f"Base de pedidos: {len(p)} linhas; base de vendedores: {len(v)} linhas.")

    # 4. indicadores
    r = o.indicadores(t, p, v)
    rv = t["reviews"]
    neg = rv[(rv["review_score"] <= 2) & (rv["review_comment_message"].fillna("").str.strip() != "")].copy()
    temas = o.classificar_temas(neg["review_comment_title"].fillna("") + " " + neg["review_comment_message"].fillna(""))
    r["comentarios_negativos"] = int(len(neg))
    r["temas_pct"] = {k: float(x) for k, x in temas.mean().items()}
    (o.OUTPUTS / "indicadores.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))

    # 5. temas e tabelas de apoio
    pd.concat([neg[["review_id", "order_id", "review_score"]].reset_index(drop=True), temas.reset_index(drop=True)], axis=1) \
        .to_csv(tab / "05_temas.csv", index=False)
    rn = o.recompra_por_nota(p)
    rn.to_csv(tab / "06_recompra_por_nota.csv", index=False)

    # 6. gráficos
    g.gmv_mensal(p, fig)
    g.distribuicao_notas(t, fig)
    g.nota_por_atraso(p, fig)
    g.temas_reclamacoes(temas, fig)
    g.tempo_postagem_transporte(r, fig)
    g.atraso_por_uf(p, fig).to_csv(tab / "07_atraso_por_uf.csv")
    g.atraso_e_nota_por_mes(p, fig)
    g.recompra(rn, fig)
    g.pareto_vendedores(v, fig)
    g.categorias(t, p, fig).to_csv(tab / "08_categorias.csv")
    hs = g.semaforo_vendedores(v, fig)
    hs.to_csv(tab / "09_health_score_vendedores.csv", index=False)

    # 7. amostras de entrada para os agentes (insumo dos casos de uso e da Fase 3)
    cols_sac = ["review_id", "order_id", "review_score", "review_comment_title", "review_comment_message"]
    neg[cols_sac].merge(p[["order_id", "order_status", "qtd_itens", "order_estimated_delivery_date",
                           "order_delivered_customer_date", "dias_atraso", "product_category_name"]],
                        on="order_id", how="left").head(200).to_csv(amo / "agente_sac_avaliacoes.csv", index=False)
    rota = p[p["entregue"]].groupby("customer_state").agg(tempo_normal_rota=("dias_transporte", "median"),
                                                          pct_atraso_rota=("atrasado", "mean")).reset_index()
    rota.to_csv(amo / "agente_logistico_rotas.csv", index=False)
    hs.sort_values("score").head(100).to_csv(amo / "agente_suporte_venda_vendedores.csv", index=False)
    cli = p.sort_values("order_purchase_timestamp").groupby("customer_unique_id").agg(
        pedidos=("order_id", "nunique"), ultima_compra=("order_purchase_timestamp", "max"),
        ultima_nota=("nota", "last"), ultimo_atraso=("atrasado", "last"),
        ultima_categoria=("product_category_name", "last"), uf=("customer_state", "last")).reset_index()
    cli.head(500).to_csv(amo / "agente_retencao_clientes.csv", index=False)

    (o.OUTPUTS / "log_execucao.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))
    print(f"Indicadores gravados em {o.OUTPUTS / 'indicadores.json'}")


if __name__ == "__main__":
    main()
