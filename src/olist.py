"""Funções de carga, tratamento e cálculo de indicadores do dataset Olist.

Usado pelos scripts numerados em src/ e pelo notebook. Todas as funções
recebem DataFrames e devolvem DataFrames ou dicionários, sem efeitos colaterais.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
PROCESSED = RAIZ / "data" / "processed"
OUTPUTS = RAIZ / "outputs"

ARQUIVOS = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "translation": "product_category_name_translation.csv",
}
DATAS_PEDIDO = [
    "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
    "order_delivered_customer_date", "order_estimated_delivery_date",
]


# ---------------------------------------------------------------- carga
def carregar(raw: Path = RAW) -> dict[str, pd.DataFrame]:
    """Lê os CSVs do Kaggle. Identificadores e CEPs ficam como texto."""
    dtypes = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str}
    t = {k: pd.read_csv(raw / v, dtype=dtypes) for k, v in ARQUIVOS.items()}
    for c in DATAS_PEDIDO:
        t["orders"][c] = pd.to_datetime(t["orders"][c], errors="coerce")
    t["items"]["shipping_limit_date"] = pd.to_datetime(t["items"]["shipping_limit_date"], errors="coerce")
    return t


def corrigir_escala_monetaria(t: dict[str, pd.DataFrame]) -> list[str]:
    """Na planilha usada pelo grupo, preço, frete e pagamento vieram multiplicados por 100
    (R$ 58,90 aparecia como 5890). Os CSVs originais do Kaggle já vêm corretos.
    A regra detecta a escala pela mediana do preço e só corrige quando necessário."""
    log = []
    if t["items"]["price"].median() > 500:
        t["items"][["price", "freight_value"]] = t["items"][["price", "freight_value"]] / 100
        t["payments"]["payment_value"] = t["payments"]["payment_value"] / 100
        log.append("Escala monetária corrigida (valores divididos por 100).")
    else:
        log.append("Escala monetária já correta (CSV original do Kaggle).")
    return log


def checar_qualidade(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Contagem de linhas, chaves duplicadas e nulos das tabelas principais."""
    chaves = {"orders": "order_id", "customers": "customer_id", "products": "product_id",
              "sellers": "seller_id", "reviews": "review_id"}
    linhas = []
    for nome, df in t.items():
        k = chaves.get(nome)
        linhas.append({
            "tabela": nome, "linhas": len(df), "colunas": df.shape[1],
            "chave": k or "-", "chaves_duplicadas": int(df[k].duplicated().sum()) if k else None,
            "pct_celulas_nulas": round(df.isna().mean().mean() * 100, 2),
        })
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- bases analíticas
def base_pedidos(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Uma linha por pedido, com datas, atraso, valores, nota, cliente e vendedor principal."""
    o = t["orders"].merge(t["customers"], on="customer_id", how="left")
    it = t["items"].groupby("order_id").agg(
        qtd_itens=("order_item_id", "count"), valor_itens=("price", "sum"), valor_frete=("freight_value", "sum"),
        vendedor=("seller_id", "first"), produto=("product_id", "first"),
        limite_postagem=("shipping_limit_date", "min")).reset_index()
    pg = t["payments"].groupby("order_id").agg(valor_pago=("payment_value", "sum")).reset_index()
    # pedidos com mais de uma avaliação (0,6%) são consolidados pela média
    rv = t["reviews"].groupby("order_id").agg(nota=("review_score", "mean")).reset_index()
    p = o.merge(it, on="order_id", how="left").merge(pg, on="order_id", how="left").merge(rv, on="order_id", how="left")
    p = p.merge(t["products"][["product_id", "product_category_name", "product_photos_qty"]],
                left_on="produto", right_on="product_id", how="left").drop(columns="product_id")
    p["entregue"] = (p["order_status"] == "delivered") & p["order_delivered_customer_date"].notna()
    dia = 86400
    p["dias_atraso"] = (p["order_delivered_customer_date"] - p["order_estimated_delivery_date"]).dt.total_seconds() / dia
    p["atrasado"] = p["entregue"] & (p["order_delivered_customer_date"] > p["order_estimated_delivery_date"])
    p["dias_ate_postagem"] = (p["order_delivered_carrier_date"] - p["order_purchase_timestamp"]).dt.total_seconds() / dia
    p["dias_transporte"] = (p["order_delivered_customer_date"] - p["order_delivered_carrier_date"]).dt.total_seconds() / dia
    p["dias_prometidos"] = (p["order_estimated_delivery_date"] - p["order_purchase_timestamp"]).dt.total_seconds() / dia
    p["dias_reais"] = (p["order_delivered_customer_date"] - p["order_purchase_timestamp"]).dt.total_seconds() / dia
    p["postou_apos_limite"] = p["order_delivered_carrier_date"] > p["limite_postagem"]
    p["mes"] = p["order_purchase_timestamp"].dt.to_period("M").astype(str)
    p["nota_baixa"] = p["nota"] <= 2
    return p


def faixa_atraso(d: float) -> str:
    if pd.isna(d) or d <= 0:
        return "No prazo"
    if d <= 3:
        return "1 a 3 dias"
    if d <= 7:
        return "4 a 7 dias"
    if d <= 14:
        return "8 a 14 dias"
    return "Mais de 14 dias"


def base_vendedores(t: dict[str, pd.DataFrame], p: pd.DataFrame) -> pd.DataFrame:
    gmv = t["items"].groupby("seller_id").agg(gmv=("price", "sum"), pedidos=("order_id", "nunique")).reset_index()
    ent = p[p["entregue"]].groupby("vendedor").agg(
        pedidos_entregues=("order_id", "count"), pct_atraso=("atrasado", "mean"),
        pct_postagem_fora=("postou_apos_limite", "mean"), nota_media=("nota", "mean"),
        pct_notas_1_2=("nota_baixa", "mean")).reset_index().rename(columns={"vendedor": "seller_id"})
    v = t["sellers"].merge(gmv, on="seller_id", how="left").merge(ent, on="seller_id", how="left")
    return v.sort_values("gmv", ascending=False)


def health_score(v: pd.DataFrame) -> pd.Series:
    """Health Score do prompt do Agente de Suporte de Venda (critério proposto pelo grupo)."""
    x, y, z = v["pct_postagem_fora"] * 100, v["pct_atraso"] * 100, v["pct_notas_1_2"] * 100
    return 0.30 * (100 - x) + 0.20 * (100 - y) + 0.25 * (25 * (v["nota_media"] - 1)) + 0.25 * (100 - z)


def semaforo(s: float) -> str:
    if pd.isna(s):
        return "sem dados"
    return "verde" if s >= 80 else ("amarelo" if s >= 60 else "vermelho")


# ---------------------------------------------------------------- temas dos comentários
def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))


TEMAS = {
    "Atraso ou não recebido": r"atras|nao (chegou|recebi|entreg)|ainda nao|aguardando|demor|prazo|nunca chegou|nao foi entregue",
    "Vendedor sem retorno": r"retorno|resposta|respond|contato|ninguem|e-?mail|atendimento|\bsac\b|satisfa[cç]|nao (atende|liga|retorna)",
    "Defeito ou qualidade": r"defeit|quebrad|danific|nao funciona|parou de funcionar|qualidade|rasgad|amassad|estragad|falsific|pessim",
    "Reembolso ou devolução": r"reembols|devolu|devolv|estorno|dinheiro de volta|cancel|troca",
    "Entrega parcial": r"(so|somente|apenas) (veio|recebi|chegou|chegaram)|faltando|falta(ndo|ram)? (um|uma|1|o|a|item|peca)|veio (so|somente|apenas)|incomplet|parcial",
    "Produto errado": r"errad|diferente do|outro produto|nao (era|e) o que|nao corresponde|trocad|cor diferente|modelo diferente",
}


def classificar_temas(coment: pd.Series) -> pd.DataFrame:
    n = coment.fillna("").map(_norm)
    return pd.DataFrame({tema: n.str.contains(re.compile(rx)) for tema, rx in TEMAS.items()})


# ---------------------------------------------------------------- indicadores principais
def indicadores(t: dict[str, pd.DataFrame], p: pd.DataFrame, v: pd.DataFrame) -> dict:
    ent = p[p["entregue"]]
    r = {}
    r["pedidos"] = int(len(p))
    r["pedidos_entregues"] = int(len(ent))
    r["gmv_itens"] = float(t["items"]["price"].sum())
    r["frete_total"] = float(t["items"]["freight_value"].sum())
    r["ticket_medio_pagamento"] = float(p["valor_pago"].mean())
    rv = t["reviews"]
    r["nota_media"] = float(rv["review_score"].mean())
    r["pct_notas_1_2"] = float((rv["review_score"] <= 2).mean())
    r["avaliacoes_1_2"] = int((rv["review_score"] <= 2).sum())
    r["pedidos_atrasados"] = int(ent["atrasado"].sum())
    r["pct_atraso"] = float(ent["atrasado"].mean())
    r["nota_no_prazo"] = float(ent.loc[~ent["atrasado"], "nota"].mean())
    r["nota_atrasado"] = float(ent.loc[ent["atrasado"], "nota"].mean())
    r["pct_nota_baixa_atrasados"] = float(ent.loc[ent["atrasado"], "nota_baixa"].mean())
    r["pct_nota_baixa_no_prazo"] = float(ent.loc[~ent["atrasado"], "nota_baixa"].mean())
    nb = ent[ent["nota_baixa"]]
    r["pct_notas_baixas_com_atraso"] = float(nb["atrasado"].mean())
    for lab, m in [("no_prazo", ~ent["atrasado"]), ("atrasado", ent["atrasado"])]:
        r[f"mediana_dias_postagem_{lab}"] = float(ent.loc[m, "dias_ate_postagem"].median())
        r[f"mediana_dias_transporte_{lab}"] = float(ent.loc[m, "dias_transporte"].median())
    r["media_dias_prometidos"] = float(ent["dias_prometidos"].mean())
    r["media_dias_reais"] = float(ent["dias_reais"].mean())
    r["pct_postagem_apos_limite"] = float(ent["postou_apos_limite"].mean())
    # recompra
    c = p.groupby("customer_unique_id")["order_id"].nunique()
    r["clientes_unicos"] = int(len(c))
    r["pct_recompra"] = float((c > 1).mean())
    r["pct_3_ou_mais"] = float((c >= 3).mean())
    # vendedores
    g = v["gmv"].fillna(0).sort_values(ascending=False)
    top = int(np.ceil(len(g) * 0.10))
    r["pct_gmv_top10_vendedores"] = float(g.iloc[:top].sum() / g.sum())
    r["pct_vendedores_ate_5_pedidos"] = float((v["pedidos"].fillna(0) <= 5).mean())
    rel = v[v["pedidos_entregues"] >= 30]
    r["vendedores_30_mais"] = int(len(rel))
    r["vendedores_atraso_15"] = int((rel["pct_atraso"] > 0.15).sum())
    r["vendedores_nota_35"] = int((rel["nota_media"] < 3.5).sum())
    # pedidos sem entrega concluída
    ne = p[~p["entregue"]]
    r["pedidos_sem_entrega"] = int(len(ne))
    r["status_sem_entrega"] = {k: int(x) for k, x in ne["order_status"].value_counts().items()}
    # impacto (hipótese): reduzir 25% dos atrasos
    dif = r["pct_nota_baixa_atrasados"] - r["pct_nota_baixa_no_prazo"]
    r["impacto_avaliacoes_negativas_evitadas"] = float(r["pedidos_atrasados"] * 0.25 * dif)
    r["impacto_1pp_recompra_clientes"] = float(r["clientes_unicos"] * 0.01)
    r["impacto_1pp_recompra_receita"] = float(r["clientes_unicos"] * 0.01 * r["ticket_medio_pagamento"])
    return r


def recompra_por_nota(p: pd.DataFrame) -> pd.DataFrame:
    """Percentual de clientes que voltaram a comprar, pela nota do primeiro pedido."""
    q = p.dropna(subset=["order_purchase_timestamp"]).sort_values("order_purchase_timestamp")
    prim = q.groupby("customer_unique_id").first()
    n = q.groupby("customer_unique_id")["order_id"].nunique()
    prim["voltou"] = n.reindex(prim.index) > 1
    prim["faixa"] = pd.cut(prim["nota"], [0, 2.5, 3.5, 4.5, 5], labels=["Notas 1-2", "Nota 3", "Nota 4", "Nota 5"])
    return prim.groupby("faixa", observed=True)["voltou"].agg(["mean", "size"]).reset_index()
