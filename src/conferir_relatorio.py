"""Confere os números de docs/relatorio_analitico.md contra o notebook.

Uso:
    python src/conferir_relatorio.py

Para cada número, o script:
1. recalcula o valor com o mesmo código do notebook (pandas/scipy sobre a base
   validada por src/dados.py);
2. exige que o valor, formatado em pt-BR, apareça no relatório;
3. quando o notebook imprime esse valor, exige que ele apareça também nas
   saídas salvas de analise_chamados.ipynb.

Também confere frases do relatório que dependem de cálculo (alertas, metas de
SLA, série semanal). Termina com código 1 se alguma conferência falhar.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import (  # noqa: E402
    CAMINHO_COM_DATA, ORDEM_PRIORIDADE, RAIZ,
    adicionar_data_abertura, carregar_chamados, preparar_tipos, validar_base,
)

base = carregar_chamados()
validar_base(base)
if CAMINHO_COM_DATA.exists():
    df = preparar_tipos(pd.read_csv(CAMINHO_COM_DATA, encoding="utf-8"))
else:
    df = preparar_tipos(adicionar_data_abertura(base))
rel = (RAIZ / "docs" / "relatorio_analitico.md").read_text(encoding="utf-8")

nb = json.loads((RAIZ / "analise_chamados.ipynb").read_text(encoding="utf-8"))
saidas = []
for c in nb["cells"]:
    for o in c.get("outputs", []):
        saidas.append("".join(o.get("text", "")))
        for tipo in ("text/plain", "text/html"):
            saidas.append("".join(o.get("data", {}).get(tipo, "")))
saidas = "\n".join(saidas)


def br(v, casas=2, milhar=False):
    s = f"{v:,.{casas}f}" if milhar else f"{v:.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


falhas, total = [], 0


def conferir(nome, texto_rel, valor_nb=None, casas=None):
    """texto_rel tem que estar no relatório; valor_nb (float) nas saídas do notebook."""
    global total
    total += 1
    erros = []
    if texto_rel not in rel:
        erros.append(f"relatório sem '{texto_rel}'")
    if valor_nb is not None:
        alvos = {f"{valor_nb:.{casas}f}", br(valor_nb, casas).replace("−", "-"), f"{valor_nb:.{casas}f}".rstrip("0").rstrip(".")}
        if not any(a in saidas for a in alvos):
            erros.append(f"notebook sem {sorted(alvos)}")
    if erros:
        falhas.append(f"{nome}: " + "; ".join(erros))


t = df["tempo_min"]
n = len(df)

# Medidas do tempo (seção 4)
conferir("média", "125,67 min", t.mean(), 2)
conferir("mediana", "110 min", t.median(), 1)
conferir("variância", br(t.var(ddof=1), 2, milhar=True) + " min²", t.var(ddof=1), 2)
conferir("desvio-padrão", br(t.std(ddof=1)) + " min", t.std(ddof=1), 2)
conferir("CV", br(t.std(ddof=1) / t.mean() * 100) + "%", t.std(ddof=1) / t.mean() * 100, 2)
q1, q3 = t.quantile([0.25, 0.75])
conferir("Q1/Q3", f"{q1:.0f} / {q3:.0f} min", q3, 1)
conferir("assimetria", br(t.skew()), t.skew(), 2)
conferir("curtose", br(t.kurt()), t.kurt(), 2)
w, p_sw = stats.shapiro(t)
conferir("Shapiro W", f"W = {br(w, 3)}", w, 3)
conferir("Shapiro p", f"p = {br(p_sw, 3)}", p_sw, 3)

# Proporções (seção 3.2)
reab = (df["reaberturas"] >= 1).mean() * 100
acima = (t > 120).mean() * 100
conferir("% reabertos", f"**{br(reab)}%**", reab, 2)
conferir("% acima 120", f"**{br(acima)}%**", acima, 2)
conferir("% alta", f"**{br((df['prioridade'] == 'Alta').mean() * 100)}%**")

# Correlações (seções 1 e 6)
sp = df[["interacoes", "reaberturas", "tempo_min", "satisfacao"]].corr("spearman")
pe = df[["interacoes", "reaberturas", "tempo_min", "satisfacao"]].corr("pearson")
conferir("ρ tempo×satisf", f"**{br(sp.loc['tempo_min', 'satisfacao'], 3)}**", sp.loc["tempo_min", "satisfacao"], 3)
conferir("ρ interações×tempo", f"ρ = **{br(sp.loc['interacoes', 'tempo_min'], 3)}**", sp.loc["interacoes", "tempo_min"], 3)
conferir("ρ reab×satisf", f"ρ = **{br(sp.loc['reaberturas', 'satisfacao'], 3)}**", sp.loc["reaberturas", "satisfacao"], 3)
conferir("r interações×tempo", f"r de Pearson = {br(pe.loc['interacoes', 'tempo_min'], 3)}", pe.loc["interacoes", "tempo_min"], 3)
reta = stats.linregress(df["interacoes"], df["tempo_min"])
conferir("reta", f"tempo ≈ {br(reta.intercept)} + {br(reta.slope)} × interações; R² = {br(reta.rvalue**2, 3)}", reta.slope, 2)
grupos = [df.loc[df["prioridade"] == p, "tempo_min"] for p in ORDEM_PRIORIDADE]
h, p_kw = stats.kruskal(*grupos)
conferir("Kruskal H", f"H = {br(h, 3)}; p = {br(p_kw, 4)}", h, 3)

# Por prioridade (resumo e 6.1)
pp = df.groupby("prioridade", observed=True).agg(med=("tempo_min", "median"), sat=("satisfacao", "mean"))
conferir("Alta mediana/satisf", f"tempo mediano de **{pp.loc['Alta', 'med']:.0f} min**, satisfação média de **{br(pp.loc['Alta', 'sat'])}**")

# Série semanal (seção 5): contagens, médias e nº de chamados Alta por semana
df["semana"] = df["data_abertura"].dt.to_period("W-SUN").dt.start_time
sem = df.groupby("semana").agg(n=("chamado", "size"), tm=("tempo_min", "mean"),
                               alta=("prioridade", lambda s: (s == "Alta").sum()))
for s, linha in sem.iterrows():
    conferir(f"semana {s:%d/%m}", f"| {s:%d/%m} | {int(linha.n)} | {br(linha.tm)} |", linha.tm, 2)
conferir("Alta por semana", ", ".join(str(a) for a in sem["alta"][:-1]) + f" e {sem['alta'].iloc[-1]}")
conferir("seção 5 sem conclusão causal", "acompanha o **mix de prioridades** de cada semana")
total += 1
if "e não uma mudança no tempo" in rel:
    falhas.append("seção 5 ainda tem 'e não uma mudança no tempo'")

# Alertas (10.2 e resumo executivo)
cond_a = (df["prioridade"] == "Alta") & (t > 120)
cond_b = df["reaberturas"] >= 2
alerta = df[cond_a | cond_b]
crit = df[cond_a & cond_b]
conferir("nº alertas 10.2", f"{len(alerta)} dos {n} chamados disparam o alerta ({len(crit)} Crítico e {len(alerta) - len(crit)} Atenção)")
conferir("nº alertas resumo", f"São {len(alerta)} dos {n} chamados que disparam o alerta da seção 10.2")
atencao = alerta[~alerta.index.isin(crit.index)]
cats_crit = sorted(crit["categoria"].unique())
conferir("categorias Crítico", f"{len(crit)} de {' ou '.join(cats_crit)} (nível Crítico)")
for _, c in atencao.iterrows():
    conferir(f"Atenção {c.chamado}", f"1 de {c.categoria} ({c.chamado}, nível Atenção)")

# SLA (10.6)
sla = df.groupby("prioridade", observed=True)["tempo_min"].quantile(0.75).to_frame("p75")
sla["meta"] = (np.ceil(sla["p75"] / 30) * 30).astype(int)
dentro = df["tempo_min"] <= df["prioridade"].map(sla["meta"]).astype(int)
por_pri = dentro.groupby(df["prioridade"], observed=True).mean() * 100
for p in ORDEM_PRIORIDADE:
    conferir(f"SLA {p}", f"**{sla.loc[p, 'meta']} min** | {br(por_pri[p])}%", por_pri[p], 2)
conferir("SLA geral", f"{dentro.sum()} dos {n} chamados ({br(dentro.mean() * 100)}%) ficam dentro da meta")
total += 1
if not (por_pri >= 75).all():
    falhas.append(f"alguma prioridade abaixo de 75%: {por_pri.round(2).to_dict()}")
total += 1
if "3/4" in rel:
    falhas.append("relatório ainda diz '3/4'")

# Seção 9
conferir("conclusão 1", "atendimentos mais longos estão associados a avaliações piores")

# Indicadores 10.1
conferir("CSAT", f"| {br(df['satisfacao'].mean())} |", df["satisfacao"].mean(), 2)
conferir("% CSAT positivo", f"| {br((df['satisfacao'] >= 4).mean() * 100)}% |")
conferir("interações/chamado", f"| {br(df['interacoes'].mean())} |")

print(f"{total} conferências, {len(falhas)} falha(s).")
for f in falhas:
    print("FALHA", f)
sys.exit(1 if falhas else 0)
