# Chamados de Suporte · Ciência de Dados

Análise estatística de chamados de suporte técnico para descobrir **o que está ligado a atendimentos mais longos e usuários menos satisfeitos**, com notebook, dashboard interativo e relatório para a gestão.

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lucaspatracao/chamados-suporte-ciencia-de-dados/blob/main/analise_chamados.ipynb)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)

**Dashboard:** <https://lucaspatracao.github.io/chamados-suporte-ciencia-de-dados/> · **Relatório:** [`docs/relatorio_analitico.md`](docs/relatorio_analitico.md)

> Atividade Integradora II · UC Ciência de Dados · Tecnólogo em Análise e Desenvolvimento de Sistemas · SENAI Antonio Adolpho Lobbe (São Carlos/SP)

---

## Problema e solução

**Pergunta do desafio:** *Quais características dos chamados estão relacionadas ao aumento do tempo de atendimento e à redução da satisfação dos usuários?*

A base tem 15 chamados com categoria, prioridade, canal, interações, reaberturas, tempo de atendimento e satisfação. O projeto valida os dados, mede distribuição, dispersão, correlações e proporções, compara grupos, testa amostragem e valores atípicos, e transforma os achados em indicadores, alertas e metas de SLA.

## Principais resultados

| Achado | Número |
|---|---|
| Tempo médio de atendimento (TMA) / mediana | 125,67 min / 110 min |
| Tempo mediano por prioridade (Baixa → Média → Alta) | 32,5 → 90 → 215 min (Kruskal-Wallis p = 0,0021) |
| Correlação tempo × satisfação (Spearman) | ρ = −0,979 |
| Correlação interações × tempo (Spearman) | ρ = 0,989 |
| Correlação reaberturas × satisfação (Spearman) | ρ = −0,955 |
| Chamados reabertos | 60,00% |
| Chamados acima de 2 h (SLA hipotético) | 46,67% |
| Chamados em alerta (Alta e > 120 min, ou ≥ 2 reaberturas) | 6 de 15 |
| Valores atípicos (IQR e z-score) | nenhum |

**Resposta curta:** os atendimentos mais longos e mais mal avaliados são os de **prioridade Alta**, com **mais interações** e **mais reaberturas**, concentrados em **Pagamento/Sistema** e no canal **Telefone**. Como todas as variáveis quantitativas se correlacionam entre si (|r| > 0,95) e os grupos se sobrepõem, **não dá para isolar a causa**: com n = 15, é associação, não causa.

> ⚠️ A coluna `data_abertura` é **simulada** (semente fixa), porque a planilha original não a traz e a questão 6 pede um gráfico de linhas. Nenhuma conclusão depende dela.

## Funcionalidades

- **Notebook** com as 16 questões do enunciado, cada uma com lógica, código comentado, resultado e interpretação.
- **Validação automática** da base com `assert` (totais, contagens e medidas conhecidas).
- **8 gráficos** em `figuras/`: barras, linhas, histograma, boxplot, duas dispersões e mapa de correlação, com a mesma cor para cada prioridade.
- **Dashboard** estático com 7 KPIs, filtros por categoria, prioridade e canal, todos os gráficos e uma tabela de chamados críticos. Funciona no celular e em modo escuro.
- **Relatório para a gestão** com resumo executivo, limitações e propostas de melhoria: indicadores, alertas, filtros, dashboards, classificação automática e SLA por prioridade.

## Gráficos

![Boxplot do tempo por prioridade](figuras/05_boxplot_tempo_por_prioridade.png)

![Reaberturas × satisfação](figuras/07_dispersao_reaberturas_satisfacao.png)

## Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3 |
| Dados e estatística | pandas, NumPy, SciPy |
| Gráficos estáticos | Matplotlib |
| Notebook | Jupyter / Google Colab |
| Dashboard | HTML + JavaScript puro + Plotly.js (CDN) |
| Publicação | GitHub Pages (pasta `/docs`) |

## Como rodar

### No Google Colab

Clique em **Abrir no Colab** (acima) e use *Ambiente de execução → Executar tudo*. Se `data/chamados.csv` não existir no ambiente, o notebook cria a base a partir dos dados embutidos no código.

### Localmente

Pré-requisito: Python 3.10 ou superior (testado com Python 3.15).

```bash
git clone https://github.com/lucaspatracao/chamados-suporte-ciencia-de-dados.git
cd chamados-suporte-ciencia-de-dados

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt

python src/dados.py              # valida a base e gera data/chamados_com_data.csv
jupyter notebook                 # abre o notebook (ou use o comando abaixo)
jupyter nbconvert --to notebook --execute --inplace analise_chamados.ipynb   # executa tudo
python src/gerar_dashboard.py    # gera docs/index.html
python src/conferir_relatorio.py # confere os números do relatório contra o notebook
```

Depois, abra `docs/index.html` no navegador. É preciso internet para carregar o Plotly.js.

## Estrutura de pastas

```text
chamados-suporte-ciencia-de-dados/
├── analise_chamados.ipynb      # análise completa (questões 1 a 16), salva executada
├── data/
│   ├── chamados.csv            # 15 chamados da atividade (original)
│   └── chamados_com_data.csv   # base completa, com data de abertura simulada
├── src/
│   ├── dados.py                # carga, validação (asserts) e data simulada
│   ├── gerar_dashboard.py      # gera docs/index.html a partir do CSV
│   └── conferir_relatorio.py   # confere os números do relatório contra o notebook
├── figuras/                    # gráficos em PNG (150 dpi)
├── docs/
│   ├── index.html              # dashboard (GitHub Pages)
│   └── relatorio_analitico.md  # relatório para a gestão
├── requirements.txt
└── README.md
```

## Decisões técnicas e aprendizados

- **Spearman como correlação principal:** satisfação é uma escala ordinal (1 a 5) e as amostras são pequenas. Pearson aparece junto, para comparação.
- **Colinearidade antes de regressão:** todos os pares de variáveis quantitativas têm |r| > 0,95, então uma regressão múltipla daria coeficientes instáveis. Usei só uma regressão simples, como ilustração.
- **Confusão entre variáveis:** todo chamado por Telefone é de prioridade Alta, e todo chamado pelo Portal é de prioridade Baixa. Cruzar as categóricas mostrou que "canal lento" e "prioridade lenta" eram os mesmos chamados.
- **Amostragem estratificada precisa de peso:** com cotas 2/2/2, a prioridade Alta fica sub-representada. Ponderar pelos estratos aproximou a média estimada da real (121,33 contra 125,67 min).
- **Números saem do código:** KPIs do dashboard são recalculados em JavaScript e conferidos contra o pandas. Os números do relatório foram copiados da saída do notebook.

## Próximos passos

- Repetir a análise com uma base real maior, com datas verdadeiras de abertura e fechamento.
- Incluir o texto dos chamados e testar a classificação automática de categoria e prioridade.
- Conectar o dashboard à fonte de dados e acompanhar o SLA por prioridade em tempo real.

## Equipe e contato

**Lucas Nunes Patracão** · [LinkedIn](https://www.linkedin.com/in/lucas-nunes-patracao2/) · [GitHub](https://github.com/lucaspatracao)
