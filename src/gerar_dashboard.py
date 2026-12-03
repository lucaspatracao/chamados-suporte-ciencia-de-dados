"""Gera o dashboard estático docs/index.html a partir da base de chamados.

Uso:
    python src/gerar_dashboard.py

Os dados de data/chamados_com_data.csv (gerado por src/dados.py) vão embutidos
na página como JSON. Todos os KPIs, gráficos e alertas são calculados no
navegador, em JavaScript puro, a partir desses dados; os filtros recalculam tudo.
Plotly.js é carregado via CDN. A página funciona no GitHub Pages (pasta /docs).
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import (  # noqa: E402
    CAMINHO_COM_DATA, ORDEM_PRIORIDADE, RAIZ,
    adicionar_data_abertura, carregar_chamados, validar_base,
)

DESTINO = RAIZ / "docs" / "index.html"
SLA_MIN = 120
AUTOR = "Lucas Nunes Patracão"


def carregar_base_completa() -> pd.DataFrame:
    """Lê a base com data simulada; se não existir, gera a partir da base original."""
    base = carregar_chamados()
    validar_base(base)
    if CAMINHO_COM_DATA.exists():
        completo = pd.read_csv(CAMINHO_COM_DATA, encoding="utf-8")
    else:
        completo = adicionar_data_abertura(base)
        completo["data_abertura"] = completo["data_abertura"].dt.strftime("%Y-%m-%d")
    return completo


def kpis_referencia(df: pd.DataFrame) -> dict:
    """KPIs calculados em pandas, para conferência com o dashboard e o notebook."""
    return {
        "total": int(len(df)),
        "tma": round(df["tempo_min"].mean(), 2),
        "mediana": float(df["tempo_min"].median()),
        "csat": round(df["satisfacao"].mean(), 2),
        "pct_reabertos": round((df["reaberturas"] >= 1).mean() * 100, 2),
        "pct_alta": round((df["prioridade"] == "Alta").mean() * 100, 2),
        "pct_acima_sla": round((df["tempo_min"] > SLA_MIN).mean() * 100, 2),
    }


MODELO_HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard de Chamados de Suporte · Atividade Integradora II</title>
<meta name="description" content="Dashboard interativo da análise de 15 chamados de suporte: tempo de atendimento, satisfação, reaberturas e alertas.">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js" charset="utf-8"></script>
<style>
  :root {
    color-scheme: light;
    --plano: #f9f9f9; --superficie: #ffffff;
    --tinta: #191919; --tinta-2: #666666;
    --grade: #e7e7e7; --eixo: #c2c2c2; --borda: rgba(11,11,11,0.10);
    --neutra: #5f6b7a;
    --baixa: #257de0; --media: #00b894; --alta: #f47230;
    --critico: #dc3c3d; --atencao: #fbb315;
    --aviso-fundo: #fff4e5; --aviso-tinta: #8a4b00;
    --destaque-fundo: #fdecec;
    --div-neg-2: #0e3d7e; --div-neg-1: #257de0; --div-zero: #efefef; --div-pos-1: #ec4647; --div-pos-2: #a32b2c;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      color-scheme: dark;
      --plano: #0b0b0b; --superficie: #191919;
      --tinta: #efefef; --tinta-2: #9c9c9c;
      --grade: #303030; --eixo: #474747; --borda: rgba(255,255,255,0.10);
      --neutra: #8b97a6;
      --baixa: #338ced; --media: #00a888; --alta: #e76624;
      --aviso-fundo: #3a2a12; --aviso-tinta: #f6c27a;
      --destaque-fundo: #3a1c1c;
      --div-neg-2: #0f4a96; --div-neg-1: #338ced; --div-zero: #383838; --div-pos-1: #eb6263; --div-pos-2: #c23b3c;
    }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--plano); color: var(--tinta);
    font-family: system-ui, -apple-system, "Segoe UI", sans-serif; line-height: 1.45;
  }
  .pagina { max-width: 1240px; margin: 0 auto; padding: 24px 16px 40px; }
  header h1 { font-size: 1.6rem; margin: 0 0 4px; }
  header p { margin: 0; color: var(--tinta-2); }
  .pergunta { margin-top: 10px !important; font-style: italic; color: var(--tinta) !important; }
  .aviso {
    background: var(--aviso-fundo); color: var(--aviso-tinta); border-radius: 8px;
    padding: 8px 12px; font-size: .9rem; margin: 14px 0 0;
  }
  .filtros {
    display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: flex-start;
    background: var(--superficie); border: 1px solid var(--borda); border-radius: 12px;
    padding: 14px 16px; margin: 20px 0 16px; position: sticky; top: 0; z-index: 5;
  }
  .grupo-filtro { display: flex; flex-direction: column; gap: 6px; }
  .grupo-filtro > span { font-size: .78rem; font-weight: 600; color: var(--tinta-2); text-transform: uppercase; letter-spacing: .04em; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip {
    border: 1px solid var(--eixo); background: transparent; color: var(--tinta-2);
    border-radius: 999px; padding: 4px 12px; font: inherit; font-size: .88rem; cursor: pointer;
  }
  .chip[aria-pressed="true"] { background: var(--tinta); border-color: var(--tinta); color: var(--superficie); }
  .chip:focus-visible, .limpar:focus-visible { outline: 2px solid var(--baixa); outline-offset: 2px; }
  .chip .bolinha { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; vertical-align: 0; }
  .limpar {
    margin-left: auto; align-self: center; border: 0; background: transparent; color: var(--tinta-2);
    font: inherit; font-size: .88rem; text-decoration: underline; cursor: pointer;
  }
  .status-filtro { width: 100%; font-size: .85rem; color: var(--tinta-2); margin: 0; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; }
  .kpi { background: var(--superficie); border: 1px solid var(--borda); border-radius: 12px; padding: 12px 14px; }
  .kpi .rotulo { font-size: .8rem; color: var(--tinta-2); }
  .kpi .valor { font-size: 1.7rem; font-weight: 650; margin-top: 2px; }
  .kpi .detalhe { font-size: .8rem; color: var(--tinta-2); }
  .graficos { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }
  .cartao { background: var(--superficie); border: 1px solid var(--borda); border-radius: 12px; padding: 14px 14px 6px; min-width: 0; }
  .cartao.largo { grid-column: 1 / -1; }
  .cartao h2 { font-size: 1rem; margin: 0 0 2px; }
  .cartao .sub { font-size: .82rem; color: var(--tinta-2); margin: 0 0 6px; }
  .grafico { width: 100%; height: 320px; }
  .grafico.alto { height: 400px; }
  .vazio { display: flex; align-items: center; justify-content: center; height: 100%; color: var(--tinta-2); font-size: .9rem; }
  .legenda { display: flex; gap: 14px; flex-wrap: wrap; font-size: .82rem; color: var(--tinta-2); margin: 0 0 4px; }
  .legenda i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: -1px; }
  section.tabela { margin-top: 16px; }
  .rolagem { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: .88rem; font-variant-numeric: tabular-nums; }
  th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--grade); white-space: nowrap; }
  th { color: var(--tinta-2); font-weight: 600; font-size: .8rem; }
  td.num, th.num { text-align: right; }
  td.dispara { background: var(--destaque-fundo); font-weight: 650; }
  .selo { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; }
  .selo i { width: 10px; height: 10px; border-radius: 2px; display: inline-block; }
  .selo.critico i { background: var(--critico); }
  .selo.atencao i { background: var(--atencao); border-radius: 50%; }
  .regra { font-size: .85rem; color: var(--tinta-2); margin: 0 0 8px; }
  details { margin-top: 16px; }
  summary { cursor: pointer; font-weight: 600; }
  footer { margin-top: 28px; font-size: .85rem; color: var(--tinta-2); border-top: 1px solid var(--grade); padding-top: 12px; }
  @media (max-width: 600px) {
    header h1 { font-size: 1.3rem; }
    .filtros { position: static; }
    .kpi .valor { font-size: 1.4rem; }
    .graficos { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<div class="pagina">
  <header>
    <h1>Chamados de Suporte: tempo, satisfação e alertas</h1>
    <p>Atividade Integradora II · UC Ciência de Dados · SENAI Antonio Adolpho Lobbe · base com __TOTAL__ chamados</p>
    <p class="pergunta">“Quais características dos chamados estão relacionadas ao aumento do tempo de atendimento e à redução da satisfação dos usuários?”</p>
    <p class="aviso">⚠ A coluna <strong>data de abertura</strong> é <strong>simulada</strong> (a planilha original não a traz). Ela só alimenta o gráfico de evolução semanal e não sustenta conclusões de negócio.</p>
  </header>

  <nav class="filtros" aria-label="Filtros">
    <div class="grupo-filtro"><span id="rot-categoria">Categoria</span><div class="chips" id="f-categoria" role="group" aria-labelledby="rot-categoria"></div></div>
    <div class="grupo-filtro"><span id="rot-prioridade">Prioridade</span><div class="chips" id="f-prioridade" role="group" aria-labelledby="rot-prioridade"></div></div>
    <div class="grupo-filtro"><span id="rot-canal">Canal</span><div class="chips" id="f-canal" role="group" aria-labelledby="rot-canal"></div></div>
    <button class="limpar" id="limpar" type="button">Limpar filtros</button>
    <p class="status-filtro" id="status-filtro" aria-live="polite"></p>
  </nav>

  <section class="kpis" aria-label="Indicadores">
    <div class="kpi"><div class="rotulo">Total de chamados</div><div class="valor" id="k-total"></div><div class="detalhe" id="k-total-d"></div></div>
    <div class="kpi"><div class="rotulo">TMA (tempo médio)</div><div class="valor" id="k-tma"></div><div class="detalhe">minutos por chamado</div></div>
    <div class="kpi"><div class="rotulo">Tempo mediano</div><div class="valor" id="k-mediana"></div><div class="detalhe">minutos</div></div>
    <div class="kpi"><div class="rotulo">CSAT (satisfação média)</div><div class="valor" id="k-csat"></div><div class="detalhe">escala de 1 a 5</div></div>
    <div class="kpi"><div class="rotulo">Reabertos</div><div class="valor" id="k-reab"></div><div class="detalhe" id="k-reab-d"></div></div>
    <div class="kpi"><div class="rotulo">Alta prioridade</div><div class="valor" id="k-alta"></div><div class="detalhe" id="k-alta-d"></div></div>
    <div class="kpi"><div class="rotulo">Acima do SLA (__SLA__ min)</div><div class="valor" id="k-sla"></div><div class="detalhe" id="k-sla-d"></div></div>
  </section>

  <div class="legenda" aria-hidden="true">
    <span><i style="background:var(--baixa)"></i>Baixa</span>
    <span><i style="background:var(--media)"></i>Média</span>
    <span><i style="background:var(--alta)"></i>Alta</span>
    <span>· cor fixa por prioridade em todos os gráficos</span>
  </div>

  <main class="graficos">
    <article class="cartao"><h2 id="t-categoria">Chamados por categoria</h2><p class="sub">Quantidade e proporção</p><div class="grafico" id="g-categoria"></div></article>
    <article class="cartao"><h2 id="t-prioridade">Chamados por prioridade</h2><p class="sub">Quantidade e proporção, de Baixa para Alta</p><div class="grafico" id="g-prioridade"></div></article>
    <article class="cartao largo"><h2>Evolução semanal: chamados e tempo médio</h2><p class="sub"><strong>⚠ Datas simuladas</strong>, apenas para demonstrar a técnica (questão 6). Painéis separados porque as escalas são diferentes.</p><div class="grafico alto" id="g-linha"></div></article>
    <article class="cartao"><h2 id="t-hist">Distribuição do tempo de atendimento</h2><p class="sub">Faixas de 50 min, com média (linha cheia) e mediana (tracejada)</p><div class="grafico" id="g-hist"></div></article>
    <article class="cartao"><h2 id="t-box">Tempo por prioridade</h2><p class="sub">Boxplot com cada chamado como ponto</p><div class="grafico" id="g-box"></div></article>
    <article class="cartao"><h2 id="t-disp1">Interações × tempo</h2><p class="sub">Cada ponto é um chamado; linha = tendência linear</p><div class="grafico" id="g-disp1"></div></article>
    <article class="cartao"><h2 id="t-disp2">Reaberturas × satisfação</h2><p class="sub">Pontos repetidos espalhados na horizontal (jitter leve)</p><div class="grafico" id="g-disp2"></div></article>
    <article class="cartao"><h2 id="t-corr">Correlação de Spearman entre as variáveis quantitativas</h2><p class="sub">Com |ρ| alto em todos os pares, as variáveis andam juntas e não é possível separar o efeito de cada uma. Associação não é causa.</p><div class="grafico" id="g-corr"></div></article>
  </main>

  <section class="cartao tabela" aria-labelledby="t-alertas">
    <h2 id="t-alertas">Chamados críticos</h2>
    <p class="regra"><strong>Regra de alerta:</strong> (A) prioridade Alta <strong>e</strong> tempo &gt; __SLA__ min; (B) reaberturas ≥ 2. <span class="selo critico"><i></i>Crítico</span> = A e B · <span class="selo atencao"><i></i>Atenção</span> = só uma delas. Células destacadas mostram o que disparou o alerta.</p>
    <div class="rolagem"><table id="tabela-alertas"></table></div>
    <details>
      <summary>Ver todos os chamados filtrados (tabela)</summary>
      <div class="rolagem"><table id="tabela-todos"></table></div>
    </details>
  </section>

  <footer>
    Dados da Atividade Integradora II — datas simuladas · Integrante: __AUTOR__ ·
    Análise completa no notebook <code>analise_chamados.ipynb</code> e no relatório <code>docs/relatorio_analitico.md</code>.
  </footer>
</div>

<script id="dados" type="application/json">__DADOS_JSON__</script>
<script>
"use strict";
// ---------------------------------------------------------------- dados e constantes
const DADOS = JSON.parse(document.getElementById("dados").textContent);
const SLA = __SLA__;
const ORDEM_PRI = __ORDEM_PRIORIDADE__;
const CATEGORIAS = __CATEGORIAS__;
const CANAIS = __CANAIS__;
const VAR_QUANT = ["interacoes", "reaberturas", "tempo_min", "satisfacao"];
const NOME_VAR = { interacoes: "Interações", reaberturas: "Reaberturas", tempo_min: "Tempo (min)", satisfacao: "Satisfação" };

// ---------------------------------------------------------------- cálculos (funções puras)
const nf = (casas) => new Intl.NumberFormat("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
const fmt = (v, casas = 2) => (Number.isFinite(v) ? nf(casas).format(v) : "—");
const fmtPct = (v, casas = 1) => (Number.isFinite(v) ? nf(casas).format(v) + "%" : "—");

function media(a) { return a.length ? a.reduce((s, x) => s + x, 0) / a.length : NaN; }
function mediana(a) {
  if (!a.length) return NaN;
  const s = [...a].sort((x, y) => x - y), n = s.length;
  return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
}
function postos(a) {
  // Postos médios (empates recebem a média das posições), como no Spearman do SciPy
  const idx = a.map((v, i) => [v, i]).sort((x, y) => x[0] - y[0]);
  const r = new Array(a.length);
  let i = 0;
  while (i < idx.length) {
    let j = i;
    while (j + 1 < idx.length && idx[j + 1][0] === idx[i][0]) j++;
    for (let k = i; k <= j; k++) r[idx[k][1]] = (i + j) / 2 + 1;
    i = j + 1;
  }
  return r;
}
function pearson(x, y) {
  if (x.length < 3) return NaN;
  const mx = media(x), my = media(y);
  let sxy = 0, sxx = 0, syy = 0;
  for (let i = 0; i < x.length; i++) {
    sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) ** 2; syy += (y[i] - my) ** 2;
  }
  return sxx === 0 || syy === 0 ? NaN : sxy / Math.sqrt(sxx * syy);
}
function spearman(x, y) { return pearson(postos(x), postos(y)); }
function regressao(x, y) {
  const mx = media(x), my = media(y);
  let sxy = 0, sxx = 0;
  for (let i = 0; i < x.length; i++) { sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) ** 2; }
  if (sxx === 0) return null;
  const inclinacao = sxy / sxx;
  return { inclinacao, intercepto: my - inclinacao * mx };
}
function alerta(c) {
  const a = c.prioridade === "Alta" && c.tempo_min > SLA;
  const b = c.reaberturas >= 2;
  return { nivel: a && b ? "Crítico" : (a || b ? "Atenção" : ""), a, b };
}
function calcularKpis(linhas) {
  const n = linhas.length, t = linhas.map((c) => c.tempo_min);
  const conta = (f) => linhas.filter(f).length;
  return {
    total: n,
    tma: media(t),
    mediana: mediana(t),
    csat: media(linhas.map((c) => c.satisfacao)),
    reabertos: conta((c) => c.reaberturas >= 1),
    alta: conta((c) => c.prioridade === "Alta"),
    acimaSla: conta((c) => c.tempo_min > SLA),
    pctReabertos: n ? conta((c) => c.reaberturas >= 1) / n * 100 : NaN,
    pctAlta: n ? conta((c) => c.prioridade === "Alta") / n * 100 : NaN,
    pctAcimaSla: n ? conta((c) => c.tempo_min > SLA) / n * 100 : NaN,
  };
}
function filtrar(dados, filtros) {
  return dados.filter((c) => filtros.categoria.has(c.categoria) && filtros.prioridade.has(c.prioridade) && filtros.canal.has(c.canal));
}
function inicioSemana(iso) {
  // Segunda-feira da semana da data (datas tratadas em UTC para não depender do fuso)
  const [a, m, d] = iso.split("-").map(Number);
  const dt = new Date(Date.UTC(a, m - 1, d));
  dt.setUTCDate(dt.getUTCDate() - ((dt.getUTCDay() + 6) % 7));
  return dt.toISOString().slice(0, 10);
}
function matrizSpearman(linhas) {
  return VAR_QUANT.map((a) => VAR_QUANT.map((b) => spearman(linhas.map((c) => c[a]), linhas.map((c) => c[b]))));
}

// ---------------------------------------------------------------- estado dos filtros
const filtros = { categoria: new Set(CATEGORIAS), prioridade: new Set(ORDEM_PRI), canal: new Set(CANAIS) };
const SEMANAS = [...new Set(DADOS.map((c) => inicioSemana(c.data_abertura)))].sort();

function tema() {
  const s = getComputedStyle(document.documentElement);
  const v = (n) => s.getPropertyValue(n).trim();
  return {
    superficie: v("--superficie"), tinta: v("--tinta"), tinta2: v("--tinta-2"),
    grade: v("--grade"), eixo: v("--eixo"), neutra: v("--neutra"),
    pri: { "Baixa": v("--baixa"), "Média": v("--media"), "Alta": v("--alta") },
    divergente: [[0, v("--div-neg-2")], [0.25, v("--div-neg-1")], [0.5, v("--div-zero")], [0.75, v("--div-pos-1")], [1, v("--div-pos-2")]],
  };
}

function layoutBase(t, extra = {}) {
  const eixo = { gridcolor: t.grade, linecolor: t.eixo, zeroline: false, tickfont: { color: t.tinta2 }, title: { font: { color: t.tinta2, size: 12 } } };
  return Object.assign({
    paper_bgcolor: t.superficie, plot_bgcolor: t.superficie, separators: ",.",
    font: { family: 'system-ui, -apple-system, "Segoe UI", sans-serif', color: t.tinta, size: 12 },
    margin: { l: 56, r: 16, t: 12, b: 48 }, showlegend: false,
    hoverlabel: { bgcolor: t.superficie, bordercolor: t.eixo, font: { color: t.tinta } },
    xaxis: Object.assign({}, eixo), yaxis: Object.assign({}, eixo),
  }, extra);
}
const CONFIG = { responsive: true, displayModeBar: false };

function titulo(id, texto) { document.getElementById(id).textContent = texto; }
function vazio(id, msg = "Nenhum chamado com os filtros atuais.") {
  Plotly.purge(id);
  document.getElementById(id).innerHTML = `<div class="vazio">${msg}</div>`;
}
function desenhar(id, dados, layout) {
  const el = document.getElementById(id);
  if (el.querySelector(".vazio")) el.innerHTML = "";
  Plotly.react(id, dados, layout, CONFIG);
}

// ---------------------------------------------------------------- gráficos
function graficoCategoria(linhas, t) {
  const n = linhas.length;
  const cont = CATEGORIAS.map((c) => linhas.filter((x) => x.categoria === c).length);
  const top = Math.max(...cont);
  document.getElementById("t-categoria").textContent = n
    ? `Mais chamados: ${CATEGORIAS.filter((c, i) => cont[i] === top).join(", ")} (${top} cada)` : "Chamados por categoria";
  if (!n) return vazio("g-categoria");
  desenhar("g-categoria", [{
    type: "bar", orientation: "h", y: CATEGORIAS, x: cont, marker: { color: t.neutra },
    text: cont.map((v) => `${v} (${fmtPct(v / n * 100)})`), textposition: "outside", cliponaxis: false,
    textfont: { color: t.tinta }, hovertemplate: "%{y}: %{x} chamados<extra></extra>",
  }], layoutBase(t, {
    margin: { l: 80, r: 70, t: 8, b: 44 }, bargap: 0.35,
    xaxis: { title: { text: "Quantidade de chamados" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1, rangemode: "tozero" },
    yaxis: { autorange: "reversed", gridcolor: "rgba(0,0,0,0)", linecolor: t.eixo },
  }));
}

function graficoPrioridade(linhas, t) {
  const n = linhas.length;
  const cont = ORDEM_PRI.map((p) => linhas.filter((x) => x.prioridade === p).length);
  document.getElementById("t-prioridade").textContent = n
    ? `Alta prioridade: ${fmtPct(cont[2] / n * 100)} dos chamados filtrados` : "Chamados por prioridade";
  if (!n) return vazio("g-prioridade");
  desenhar("g-prioridade", [{
    type: "bar", x: ORDEM_PRI, y: cont, marker: { color: ORDEM_PRI.map((p) => t.pri[p]) },
    text: cont.map((v) => `${v} (${fmtPct(v / n * 100)})`), textposition: "outside", cliponaxis: false,
    textfont: { color: t.tinta }, hovertemplate: "%{x}: %{y} chamados<extra></extra>",
  }], layoutBase(t, {
    margin: { l: 56, r: 16, t: 24, b: 48 }, bargap: 0.4,
    xaxis: { title: { text: "Prioridade" }, linecolor: t.eixo, gridcolor: "rgba(0,0,0,0)" },
    yaxis: { title: { text: "Quantidade de chamados" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1, rangemode: "tozero" },
  }));
}

function graficoLinha(linhas, t) {
  if (!linhas.length) return vazio("g-linha");
  const rot = SEMANAS.map((s) => s.slice(8, 10) + "/" + s.slice(5, 7));
  const porSemana = SEMANAS.map((s) => linhas.filter((c) => inicioSemana(c.data_abertura) === s));
  const qtd = porSemana.map((g) => g.length);
  const tm = porSemana.map((g) => (g.length ? media(g.map((c) => c.tempo_min)) : null));
  const eixoX = { gridcolor: t.grade, linecolor: t.eixo, tickfont: { color: t.tinta2 } };
  desenhar("g-linha", [
    { type: "scatter", mode: "lines+markers+text", x: rot, y: qtd, line: { color: t.neutra, width: 2 }, marker: { size: 9, color: t.neutra },
      text: qtd.map(String), textposition: "top center", textfont: { color: t.tinta }, cliponaxis: false,
      hovertemplate: "Semana de %{x}<br>%{y} chamados<extra>datas simuladas</extra>", xaxis: "x", yaxis: "y" },
    { type: "scatter", mode: "lines+markers+text", x: rot, y: tm, connectgaps: false, line: { color: t.neutra, width: 2 }, marker: { size: 9, color: t.neutra },
      text: tm.map((v) => (v === null ? "" : fmt(v, 1))), textposition: "top center", textfont: { color: t.tinta }, cliponaxis: false,
      hovertemplate: "Semana de %{x}<br>tempo médio: %{y:.1f} min<extra>datas simuladas</extra>", xaxis: "x2", yaxis: "y2" },
  ], layoutBase(t, {
    margin: { l: 60, r: 16, t: 26, b: 52 },
    grid: { rows: 2, columns: 1, pattern: "independent", roworder: "top to bottom" },
    xaxis: Object.assign({ matches: "x2", showticklabels: false }, eixoX),
    xaxis2: Object.assign({ title: { text: "Semana de abertura (início na segunda-feira)", font: { color: t.tinta2, size: 12 } } }, eixoX),
    yaxis: { title: { text: "Chamados" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, rangemode: "tozero", dtick: 1, range: [0, Math.max(...qtd) + 1.5] },
    yaxis2: { title: { text: "Tempo médio (min)" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, rangemode: "tozero",
              range: [0, Math.max(...tm.filter((v) => v !== null)) * 1.3] },
    annotations: [{ text: "⚠ DATAS SIMULADAS", xref: "paper", yref: "paper", x: 1, y: 1.07, xanchor: "right", showarrow: false,
                    font: { color: "#dc3c3d", size: 12 } }],
  }));
}

function graficoHistograma(linhas, t) {
  if (!linhas.length) { titulo("t-hist", "Distribuição do tempo de atendimento"); return vazio("g-hist"); }
  const tempos = linhas.map((c) => c.tempo_min);
  const faixas = [0, 50, 100, 150, 200, 250];
  const cont = faixas.map((f) => tempos.filter((v) => v >= f && v < f + 50).length);
  const me = media(tempos), md = mediana(tempos), topo = Math.max(...cont);
  document.getElementById("t-hist").textContent =
    me > md ? "Média acima da mediana: cauda de chamados longos" : (me < md ? "Média abaixo da mediana" : "Média igual à mediana");
  const linhaV = (x, dash) => ({ type: "line", x0: x, x1: x, y0: 0, y1: topo + 0.6, line: { color: t.tinta, width: 2, dash } });
  desenhar("g-hist", [{
    type: "bar", x: faixas.map((f) => f + 25), y: cont, width: 48, marker: { color: t.neutra },
    customdata: faixas.map((f) => `${f}–${f + 50} min`), hovertemplate: "%{customdata}: %{y} chamados<extra></extra>",
  }], layoutBase(t, {
    margin: { l: 56, r: 16, t: 30, b: 48 },
    xaxis: { title: { text: "Tempo de atendimento (min)" }, range: [0, 300], dtick: 50, gridcolor: "rgba(0,0,0,0)", linecolor: t.eixo },
    yaxis: { title: { text: "Quantidade de chamados" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1, range: [0, topo + 1] },
    shapes: [linhaV(me, "solid"), linhaV(md, "dash")],
    annotations: [
      { x: me, y: topo + 0.6, text: `média ${fmt(me)}`, showarrow: false, xanchor: me >= md ? "left" : "right", yanchor: "bottom", font: { color: t.tinta, size: 11 } },
      { x: md, y: topo + 0.6, text: `mediana ${fmt(md, md % 1 ? 1 : 0)}`, showarrow: false, xanchor: me >= md ? "right" : "left", yanchor: "bottom", font: { color: t.tinta, size: 11 } },
    ],
  }));
}

function graficoBoxplot(linhas, t) {
  const presentes = ORDEM_PRI.filter((p) => linhas.some((c) => c.prioridade === p));
  if (!presentes.length) { titulo("t-box", "Tempo por prioridade"); return vazio("g-box"); }
  const med = presentes.map((p) => mediana(linhas.filter((c) => c.prioridade === p).map((c) => c.tempo_min)));
  document.getElementById("t-box").textContent = "Mediana do tempo: " + presentes.map((p, i) => `${p} ${fmt(med[i], med[i] % 1 ? 1 : 0)}`).join(" → ") + " min";
  desenhar("g-box", presentes.map((p) => {
    const g = linhas.filter((c) => c.prioridade === p);
    return {
      type: "box", name: `${p} (n = ${g.length})`, y: g.map((c) => c.tempo_min), customdata: g.map((c) => c.chamado),
      boxpoints: "all", jitter: 0.35, pointpos: 0, quartilemethod: "linear",
      marker: { color: t.pri[p], size: 9, line: { color: t.superficie, width: 1.5 } },
      line: { color: t.pri[p], width: 1.5 }, fillcolor: t.pri[p] + "40",
      hovertemplate: "Chamado %{customdata}<br>%{y} min<extra></extra>",
    };
  }), layoutBase(t, {
    xaxis: { title: { text: "Prioridade" }, linecolor: t.eixo, gridcolor: "rgba(0,0,0,0)" },
    yaxis: { title: { text: "Tempo de atendimento (min)" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false },
  }));
}

function graficoDispersao1(linhas, t) {
  if (!linhas.length) { titulo("t-disp1", "Interações × tempo"); return vazio("g-disp1"); }
  const x = linhas.map((c) => c.interacoes), y = linhas.map((c) => c.tempo_min);
  const r = pearson(x, y), reta = regressao(x, y);
  document.getElementById("t-disp1").textContent = Number.isFinite(r)
    ? `Interações × tempo: r de Pearson = ${fmt(r, 3)}` : "Interações × tempo (r indisponível: poucos chamados ou sem variação)";
  const tracos = [];
  if (reta && Number.isFinite(r)) {
    const xs = [Math.min(...x) - 0.3, Math.max(...x) + 0.3];
    tracos.push({ type: "scatter", mode: "lines", x: xs, y: xs.map((v) => reta.intercepto + reta.inclinacao * v),
                  line: { color: t.tinta2, width: 2 }, hoverinfo: "skip" });
  }
  ORDEM_PRI.forEach((p) => {
    const g = linhas.filter((c) => c.prioridade === p);
    if (!g.length) return;
    tracos.push({ type: "scatter", mode: "markers", name: p, x: g.map((c) => c.interacoes), y: g.map((c) => c.tempo_min),
      customdata: g.map((c) => [c.chamado, c.categoria]),
      marker: { color: t.pri[p], size: 11, line: { color: t.superficie, width: 1.5 } },
      hovertemplate: `Chamado %{customdata[0]} (%{customdata[1]}, ${p})<br>%{x} interações · %{y} min<extra></extra>` });
  });
  desenhar("g-disp1", tracos, layoutBase(t, {
    xaxis: { title: { text: "Número de interações" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1 },
    yaxis: { title: { text: "Tempo de atendimento (min)" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false },
  }));
}

function graficoDispersao2(linhas, t) {
  if (!linhas.length) { titulo("t-disp2", "Reaberturas × satisfação"); return vazio("g-disp2"); }
  const rho = spearman(linhas.map((c) => c.reaberturas), linhas.map((c) => c.satisfacao));
  document.getElementById("t-disp2").textContent = Number.isFinite(rho)
    ? `Reaberturas × satisfação: ρ de Spearman = ${fmt(rho, 3)}` : "Reaberturas × satisfação (ρ indisponível: poucos chamados ou sem variação)";
  // Jitter determinístico: chamados da mesma combinação lado a lado (passo 0,16)
  const ordenado = [...linhas].sort((a, b) => a.reaberturas - b.reaberturas || a.satisfacao - b.satisfacao ||
    ORDEM_PRI.indexOf(a.prioridade) - ORDEM_PRI.indexOf(b.prioridade) || a.chamado - b.chamado);
  const grupos = {};
  ordenado.forEach((c) => { const k = c.reaberturas + "|" + c.satisfacao; (grupos[k] = grupos[k] || []).push(c); });
  const pos = new Map();
  Object.values(grupos).forEach((g) => g.forEach((c, i) => pos.set(c.chamado, c.reaberturas + (i - (g.length - 1) / 2) * 0.16)));
  const tracos = ORDEM_PRI.map((p) => {
    const g = linhas.filter((c) => c.prioridade === p);
    return { type: "scatter", mode: "markers", name: p, x: g.map((c) => pos.get(c.chamado)), y: g.map((c) => c.satisfacao),
      customdata: g.map((c) => [c.chamado, c.reaberturas]),
      marker: { color: t.pri[p], size: 11, line: { color: t.superficie, width: 1.5 } },
      hovertemplate: `Chamado %{customdata[0]} (${p})<br>%{customdata[1]} reabertura(s) · satisfação %{y}<extra></extra>` };
  }).filter((tr) => tr.x.length);
  const anot = Object.values(grupos).map((g) => ({ x: g[0].reaberturas + (g.length - 1) / 2 * 0.16, y: g[0].satisfacao, text: `n=${g.length}`,
    showarrow: false, xanchor: "left", xshift: 10, font: { color: t.tinta2, size: 11 } }));
  desenhar("g-disp2", tracos, layoutBase(t, {
    xaxis: { title: { text: "Reaberturas (quantidade)" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1, range: [-0.45, 3.65] },
    yaxis: { title: { text: "Satisfação (1 a 5)" }, gridcolor: t.grade, linecolor: t.eixo, zeroline: false, dtick: 1, range: [0.5, 5.5] },
    annotations: anot,
  }));
}

function graficoCorrelacao(linhas, t) {
  if (linhas.length < 3) { titulo("t-corr", "Correlação de Spearman entre as variáveis quantitativas"); return vazio("g-corr", "São necessários pelo menos 3 chamados para calcular correlações."); }
  const m = matrizSpearman(linhas);
  const fora = m.flatMap((l, i) => l.filter((v, j) => i !== j && Number.isFinite(v)).map(Math.abs));
  document.getElementById("t-corr").textContent = fora.length
    ? `Correlação de Spearman: menor |ρ| fora da diagonal = ${fmt(Math.min(...fora), 3)}` : "Correlação de Spearman";
  const nomes = VAR_QUANT.map((v) => NOME_VAR[v]);
  desenhar("g-corr", [{
    type: "heatmap", x: nomes, y: nomes, z: m.map((l) => l.map((v) => (Number.isFinite(v) ? v : null))),
    zmin: -1, zmax: 1, colorscale: t.divergente, xgap: 2, ygap: 2,
    text: m.map((l) => l.map((v) => (Number.isFinite(v) ? fmt(v, 2) : "—"))), texttemplate: "%{text}",
    textfont: { size: 13 }, hovertemplate: "%{y} × %{x}: ρ = %{text}<extra></extra>",
    colorbar: { title: { text: "ρ", side: "right" }, thickness: 12, tickfont: { color: t.tinta2 }, outlinewidth: 0 },
  }], layoutBase(t, {
    margin: { l: 92, r: 8, t: 8, b: 84 },
    xaxis: { gridcolor: "rgba(0,0,0,0)", linecolor: t.eixo, tickangle: -35, automargin: true }, yaxis: { autorange: "reversed", gridcolor: "rgba(0,0,0,0)", linecolor: t.eixo },
  }));
}

// ---------------------------------------------------------------- KPIs e tabelas
function atualizarKpis(linhas) {
  const k = calcularKpis(linhas);
  const set = (id, v) => { document.getElementById(id).textContent = v; };
  set("k-total", k.total);
  set("k-total-d", `de ${DADOS.length} chamados na base`);
  set("k-tma", fmt(k.tma));
  set("k-mediana", fmt(k.mediana, k.mediana % 1 ? 1 : 0));
  set("k-csat", fmt(k.csat));
  set("k-reab", fmtPct(k.pctReabertos));
  set("k-reab-d", `${k.reabertos} com reaberturas ≥ 1`);
  set("k-alta", fmtPct(k.pctAlta));
  set("k-alta-d", `${k.alta} chamados`);
  set("k-sla", fmtPct(k.pctAcimaSla));
  set("k-sla-d", `${k.acimaSla} com tempo > ${SLA} min (SLA hipotético)`);
}

const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
const fmtData = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4);

function atualizarTabelas(linhas) {
  const comAlerta = linhas.map((c) => Object.assign({}, c, { al: alerta(c) })).filter((c) => c.al.nivel)
    .sort((a, b) => (a.al.nivel === b.al.nivel ? b.tempo_min - a.tempo_min : (a.al.nivel === "Crítico" ? -1 : 1)));
  const cab = `<thead><tr><th>Alerta</th><th class="num">Chamado</th><th>Categoria</th><th>Prioridade</th><th>Canal</th>
    <th class="num">Tempo (min)</th><th class="num">Reaberturas</th><th class="num">Satisfação</th><th>Motivo</th></tr></thead>`;
  const corpo = comAlerta.map((c) => {
    const motivo = [c.al.a ? `Alta e > ${SLA} min` : "", c.al.b ? "≥ 2 reaberturas" : ""].filter(Boolean).join(" e ");
    const selo = c.al.nivel === "Crítico" ? '<span class="selo critico"><i></i>Crítico</span>' : '<span class="selo atencao"><i></i>Atenção</span>';
    return `<tr><td>${selo}</td><td class="num">${c.chamado}</td><td>${esc(c.categoria)}</td>
      <td class="${c.al.a ? "dispara" : ""}">${esc(c.prioridade)}</td><td>${esc(c.canal)}</td>
      <td class="num ${c.al.a ? "dispara" : ""}">${c.tempo_min}</td><td class="num ${c.al.b ? "dispara" : ""}">${c.reaberturas}</td>
      <td class="num">${c.satisfacao}</td><td>${motivo}</td></tr>`;
  }).join("");
  document.getElementById("tabela-alertas").innerHTML = comAlerta.length
    ? cab + `<tbody>${corpo}</tbody><caption style="caption-side:bottom;text-align:left;padding-top:8px;color:var(--tinta-2);font-size:.82rem">${comAlerta.length} de ${linhas.length} chamados filtrados em alerta (Crítico: ${comAlerta.filter((c) => c.al.nivel === "Crítico").length}, Atenção: ${comAlerta.filter((c) => c.al.nivel === "Atenção").length}).</caption>`
    : `<tbody><tr><td>Nenhum chamado em alerta com os filtros atuais.</td></tr></tbody>`;

  const todos = [...linhas].sort((a, b) => a.chamado - b.chamado).map((c) => `<tr><td class="num">${c.chamado}</td><td>${fmtData(c.data_abertura)}*</td>
    <td>${esc(c.categoria)}</td><td>${esc(c.prioridade)}</td><td>${esc(c.canal)}</td><td class="num">${c.interacoes}</td>
    <td class="num">${c.reaberturas}</td><td class="num">${c.tempo_min}</td><td class="num">${c.satisfacao}</td><td>${alerta(c).nivel || "—"}</td></tr>`).join("");
  document.getElementById("tabela-todos").innerHTML = `<thead><tr><th class="num">Chamado</th><th>Abertura*</th><th>Categoria</th><th>Prioridade</th>
    <th>Canal</th><th class="num">Interações</th><th class="num">Reaberturas</th><th class="num">Tempo (min)</th><th class="num">Satisfação</th><th>Alerta</th></tr></thead>
    <tbody>${todos}</tbody><caption style="caption-side:bottom;text-align:left;padding-top:8px;color:var(--tinta-2);font-size:.82rem">* Datas simuladas.</caption>`;
}

// ---------------------------------------------------------------- filtros (interface)
function montarChips(id, valores, chave, comCor) {
  const caixa = document.getElementById(id);
  caixa.innerHTML = valores.map((v) => `<button type="button" class="chip" aria-pressed="true" data-valor="${esc(v)}">` +
    (comCor ? `<span class="bolinha" style="background:var(--${v === "Média" ? "media" : v.toLowerCase()})"></span>` : "") + `${esc(v)}</button>`).join("");
  caixa.addEventListener("click", (ev) => {
    const b = ev.target.closest(".chip");
    if (!b) return;
    const v = b.dataset.valor, ligado = b.getAttribute("aria-pressed") === "true";
    b.setAttribute("aria-pressed", String(!ligado));
    if (ligado) filtros[chave].delete(v); else filtros[chave].add(v);
    atualizar();
  });
}

function atualizar() {
  const linhas = filtrar(DADOS, filtros);
  const t = tema();
  const ativos = ["categoria", "prioridade", "canal"].filter((k) => filtros[k].size < { categoria: CATEGORIAS, prioridade: ORDEM_PRI, canal: CANAIS }[k].length);
  document.getElementById("status-filtro").textContent = ativos.length
    ? `Mostrando ${linhas.length} de ${DADOS.length} chamados (filtro em: ${ativos.join(", ")}). Clique nos itens para incluir ou excluir.`
    : `Mostrando todos os ${DADOS.length} chamados. Clique nos itens para incluir ou excluir.`;
  atualizarKpis(linhas);
  graficoCategoria(linhas, t);
  graficoPrioridade(linhas, t);
  graficoLinha(linhas, t);
  graficoHistograma(linhas, t);
  graficoBoxplot(linhas, t);
  graficoDispersao1(linhas, t);
  graficoDispersao2(linhas, t);
  graficoCorrelacao(linhas, t);
  atualizarTabelas(linhas);
}

montarChips("f-categoria", CATEGORIAS, "categoria", false);
montarChips("f-prioridade", ORDEM_PRI, "prioridade", true);
montarChips("f-canal", CANAIS, "canal", false);
document.getElementById("limpar").addEventListener("click", () => {
  filtros.categoria = new Set(CATEGORIAS); filtros.prioridade = new Set(ORDEM_PRI); filtros.canal = new Set(CANAIS);
  document.querySelectorAll(".chip").forEach((b) => b.setAttribute("aria-pressed", "true"));
  atualizar();
});
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", atualizar);
if (window.Plotly) atualizar();
else document.querySelectorAll(".grafico").forEach((g) => { g.innerHTML = '<div class="vazio">Não foi possível carregar o Plotly (verifique a conexão).</div>'; });
</script>
</body>
</html>
"""


def gerar_html(df: pd.DataFrame) -> str:
    registros = df[[
        "chamado", "categoria", "prioridade", "canal", "interacoes",
        "reaberturas", "tempo_min", "satisfacao", "data_abertura",
    ]].to_dict(orient="records")
    # Ordem fixa: categorias e canais do mais ao menos frequente (empate: ordem alfabética)
    categorias = sorted(df["categoria"].unique(), key=lambda c: (-(df["categoria"] == c).sum(), c))
    canais = sorted(df["canal"].unique(), key=lambda c: (-(df["canal"] == c).sum(), c))

    def js(valor):
        # JSON seguro para embutir dentro de <script>
        return json.dumps(valor, ensure_ascii=False).replace("</", "<\\/")

    html = MODELO_HTML
    trocas = {
        "__DADOS_JSON__": js(registros),
        "__ORDEM_PRIORIDADE__": js(ORDEM_PRIORIDADE),
        "__CATEGORIAS__": js(categorias),
        "__CANAIS__": js(canais),
        "__SLA__": str(SLA_MIN),
        "__TOTAL__": str(len(df)),
        "__AUTOR__": AUTOR,
    }
    for marcador, valor in trocas.items():
        html = html.replace(marcador, valor)
    assert "__" not in html.replace("__proto__", ""), "Marcador não substituído no HTML"
    return html


def main() -> None:
    df = carregar_base_completa()
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(gerar_html(df), encoding="utf-8")
    print(f"Dashboard gerado em: {DESTINO.relative_to(RAIZ)}")
    print("KPIs de referência (base completa, sem filtros):")
    for nome, valor in kpis_referencia(df).items():
        print(f"  {nome}: {valor}")


if __name__ == "__main__":
    main()
