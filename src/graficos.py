"""Gráficos do diagnóstico (PNG estáticos usados no relatório executivo)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import pandas as pd

import olist as o

AZUL, MARINHO, LARANJA, VERDE, CINZA = "#2347D6", "#0F1B3D", "#E5533D", "#14A394", "#9AA3BD"
TXT, GRID = "#1D2747", "#E3E6EE"

plt.rcParams.update({
    "font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "axes.edgecolor": "#C9D1E3",
    "axes.labelcolor": TXT, "xtick.color": TXT, "ytick.color": TXT, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight",
    "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlelocation": "left", "axes.titlecolor": MARINHO,
})


def _br(x, casas=1):
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _salvar(fig, destino: Path, nome: str):
    destino.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino / f"{nome}.png", facecolor="white")
    plt.close(fig)


def gmv_mensal(p, destino):
    s = p[(p["mes"] >= "2017-01") & (p["mes"] <= "2018-08")].groupby("mes")["valor_itens"].sum() / 1000
    fig, ax = plt.subplots(figsize=(9, 3.6))
    cores = [LARANJA if m == "2017-11" else AZUL for m in s.index]
    ax.bar(range(len(s)), s.values, color=cores, width=0.7)
    ax.set_xticks(range(len(s)), [m[2:4] + "/" + m[5:] for m in s.index], rotation=0, fontsize=8)
    ax.set_title("Vendas mensais de itens (R$ mil)")
    ax.annotate(f"Black Friday\nR$ {_br(s['2017-11']/1000,2)} mi", (list(s.index).index("2017-11"), s["2017-11"]),
                xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=TXT)
    ax.set_ylim(0, s.max() * 1.22)
    _salvar(fig, destino, "gmv_mensal")


def distribuicao_notas(t, destino):
    s = t["reviews"]["review_score"].value_counts(normalize=True).sort_index() * 100
    fig, ax = plt.subplots(figsize=(5, 3.6))
    cores = [LARANJA if n <= 2 else AZUL for n in s.index]
    ax.bar(s.index.astype(str), s.values, color=cores, width=0.6)
    for i, v in enumerate(s.values):
        ax.text(i, v + 1, f"{_br(v)}%", ha="center", fontsize=9)
    ax.set_title("Distribuição das notas (% das avaliações)")
    ax.set_xlabel("Nota"); ax.set_ylim(0, s.max() * 1.15); ax.yaxis.set_major_formatter(mt.PercentFormatter(decimals=0))
    _salvar(fig, destino, "distribuicao_notas")


def nota_por_atraso(p, destino):
    e = p[p["entregue"]].copy()
    e["faixa"] = e["dias_atraso"].map(o.faixa_atraso)
    ordem = ["No prazo", "1 a 3 dias", "4 a 7 dias", "8 a 14 dias", "Mais de 14 dias"]
    s = e.groupby("faixa")["nota"].mean().reindex(ordem)
    fig, ax = plt.subplots(figsize=(5, 3.6))
    ax.bar(range(5), s.values, color=[AZUL] + [LARANJA] * 4, width=0.6)
    for i, v in enumerate(s.values):
        ax.text(i, v + 0.08, _br(v, 2), ha="center", fontsize=9)
    ax.set_xticks(range(5), ["No prazo", "1–3 d", "4–7 d", "8–14 d", ">14 d"])
    ax.set_title("Nota média por dias de atraso"); ax.set_ylim(0, 5)
    _salvar(fig, destino, "nota_por_atraso")


def temas_reclamacoes(temas: pd.DataFrame, destino):
    s = (temas.mean() * 100).sort_values()
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.barh(s.index, s.values, color=[LARANJA if v == s.max() else AZUL for v in s.values], height=0.6)
    for i, v in enumerate(s.values):
        ax.text(v + 0.6, i, f"{_br(v,0)}%", va="center", fontsize=9)
    ax.set_title(f"Temas dos {len(temas):,} comentários de notas 1 e 2".replace(",", "."))
    ax.xaxis.set_major_formatter(mt.PercentFormatter(decimals=0)); ax.set_xlim(0, s.max() * 1.15)
    ax.grid(axis="y", visible=False)
    _salvar(fig, destino, "temas_reclamacoes")


def tempo_postagem_transporte(r, destino):
    fig, ax = plt.subplots(figsize=(5, 2.8))
    grupos = ["No prazo", "Atrasados"]
    post = [r["mediana_dias_postagem_no_prazo"], r["mediana_dias_postagem_atrasado"]]
    trans = [r["mediana_dias_transporte_no_prazo"], r["mediana_dias_transporte_atrasado"]]
    ax.barh(grupos, post, color=MARINHO, height=0.5, label="Até a postagem (vendedor)")
    ax.barh(grupos, trans, left=[x + 0.25 for x in post], color=LARANJA, height=0.5, label="Transporte")
    for i in range(2):
        ax.text(post[i] + trans[i] + 0.8, i, f"{_br(post[i])} + {_br(trans[i])} dias", va="center", fontsize=9)
    ax.set_title("Mediana de dias por etapa"); ax.set_xlim(0, 36); ax.invert_yaxis()
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2); ax.grid(axis="y", visible=False)
    _salvar(fig, destino, "tempo_postagem_transporte")


def atraso_por_uf(p, destino):
    e = p[p["entregue"]]
    g = e.groupby("customer_state").agg(n=("order_id", "count"), atraso=("atrasado", "mean"), prazo=("dias_reais", "mean"))
    g = g[g["n"] >= 300].sort_values("atraso", ascending=False)
    media = e["atrasado"].mean() * 100
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(g.index, g["atraso"] * 100, color=[LARANJA if v * 100 > 15 else AZUL for v in g["atraso"]], width=0.7)
    ax.axhline(media, color=MARINHO, lw=1.2, ls="--")
    ax.text(len(g) - 0.5, media + 0.6, f"Brasil {_br(media)}%", ha="right", fontsize=9, color=MARINHO)
    ax.set_title("Pedidos entregues com atraso por UF (estados com 300+ pedidos)")
    ax.yaxis.set_major_formatter(mt.PercentFormatter(decimals=0)); ax.tick_params(axis="x", labelsize=9)
    _salvar(fig, destino, "atraso_por_uf")
    return g


def atraso_e_nota_por_mes(p, destino):
    e = p[p["entregue"] & (p["mes"] >= "2017-01") & (p["mes"] <= "2018-08")]
    g = e.groupby("mes").agg(atraso=("atrasado", "mean"), nota=("nota", "mean"))
    x = range(len(g)); lab = [m[2:4] + "/" + m[5:] for m in g.index]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 4.4), sharex=True, gridspec_kw={"hspace": 0.35})
    a1.bar(x, g["atraso"] * 100, color=[LARANJA if v > 0.12 else AZUL for v in g["atraso"]], width=0.7)
    a1.set_title("Atrasos por mês de compra (%)"); a1.yaxis.set_major_formatter(mt.PercentFormatter(decimals=0))
    a2.plot(x, g["nota"], color=MARINHO, lw=2, marker="o", ms=4)
    a2.set_title("Nota média por mês de compra"); a2.set_ylim(3.6, 4.5)
    a2.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: _br(v, 2)))
    a2.set_xticks(list(x), lab, fontsize=8)
    _salvar(fig, destino, "atraso_e_nota_por_mes")


def recompra(rn, destino):
    fig, ax = plt.subplots(figsize=(5, 3.4))
    ax.bar(rn["faixa"].astype(str), rn["mean"] * 100, color=VERDE, width=0.6)
    for i, v in enumerate(rn["mean"] * 100):
        ax.text(i, v + 0.1, f"{_br(v)}%", ha="center", fontsize=9)
    ax.set_title("Clientes que voltaram a comprar,\npela nota do primeiro pedido")
    ax.set_ylim(0, 4.5); ax.yaxis.set_major_formatter(mt.PercentFormatter(decimals=0))
    _salvar(fig, destino, "recompra_por_nota")


def pareto_vendedores(v, destino):
    g = v["gmv"].fillna(0).sort_values(ascending=False).reset_index(drop=True)
    acum = g.cumsum() / g.sum() * 100
    pct_v = (g.index + 1) / len(g) * 100
    fig, ax = plt.subplots(figsize=(5, 3.4))
    ax.plot(pct_v, acum, color=AZUL, lw=2)
    i10 = int(-(-len(g) * 0.10 // 1)) - 1
    ax.scatter([10], [acum[i10]], color=LARANJA, s=40, zorder=3)
    ax.annotate(f"10% dos vendedores\n= {_br(acum[i10],1)}% das vendas", (10, acum[i10]), xytext=(18, 50),
                textcoords="data", fontsize=9, arrowprops=dict(arrowstyle="-", color=TXT, lw=0.8))
    ax.set_title("Concentração das vendas por vendedor")
    ax.set_xlabel("% dos vendedores"); ax.set_ylabel("% acumulado das vendas")
    ax.xaxis.set_major_formatter(mt.PercentFormatter(decimals=0)); ax.yaxis.set_major_formatter(mt.PercentFormatter(decimals=0))
    _salvar(fig, destino, "pareto_vendedores")


def categorias(t, p, destino):
    it = t["items"].merge(t["products"][["product_id", "product_category_name"]], on="product_id")
    it = it.merge(p[["order_id", "nota"]], on="order_id", how="left")
    g = it.groupby("product_category_name").agg(n=("order_id", "size"), nota=("nota", "mean"),
                                                frete=("freight_value", "sum"), preco=("price", "sum"))
    g = g[g["n"] >= 1500].copy(); g["pct_frete"] = g["frete"] / g["preco"] * 100
    g = g.sort_values("nota")
    nomes = [c.replace("_", " ") for c in g.index]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 4.6), sharey=True, gridspec_kw={"wspace": 0.08})
    a1.barh(nomes, g["nota"], color=[LARANJA if v < 4 else AZUL for v in g["nota"]], height=0.6)
    a1.set_xlim(3, 4.4); a1.set_xticks([3, 3.5, 4]); a1.set_title("Nota média"); a1.grid(axis="y", visible=False)
    a2.barh(nomes, g["pct_frete"], color=MARINHO, height=0.6)
    a2.set_title("Frete em % do preço"); a2.xaxis.set_major_formatter(mt.PercentFormatter(decimals=0)); a2.grid(axis="y", visible=False)
    a1.tick_params(axis="y", labelsize=8)
    _salvar(fig, destino, "categorias_nota_frete")
    return g


def semaforo_vendedores(v, destino):
    rel = v[v["pedidos_entregues"] >= 30].copy()
    rel["score"] = o.health_score(rel)
    rel["semaforo"] = rel["score"].map(o.semaforo)
    fig, ax = plt.subplots(figsize=(7, 3.2))
    bins = list(range(30, 101, 2))
    for lo, hi, cor in [(0, 60, LARANJA), (60, 80, "#E3A52B"), (80, 101, VERDE)]:
        sub = rel[(rel["score"] >= lo) & (rel["score"] < hi)]["score"]
        ax.hist(sub, bins=bins, color=cor, rwidth=0.85)
    cont = rel["semaforo"].value_counts()
    ax.set_title(f"Health Score dos {len(rel)} vendedores com 30+ pedidos entregues")
    ax.text(0.02, 0.92, f"Vermelho (<60): {cont.get('vermelho',0)}   Amarelo (60–79): {cont.get('amarelo',0)}   Verde (80+): {cont.get('verde',0)}",
            transform=ax.transAxes, fontsize=9, color=TXT)
    ax.set_xlabel("Health Score"); ax.set_ylabel("Vendedores")
    _salvar(fig, destino, "health_score_vendedores")
    return rel
