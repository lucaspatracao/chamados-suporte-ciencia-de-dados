# Relatório Analítico: Chamados de Suporte

**Atividade Integradora II · UC Ciência de Dados · Tecnólogo em ADS · SENAI Antonio Adolpho Lobbe (São Carlos/SP)**
**Autor:** Lucas Nunes Patracão · **Data:** 03/12/2026 · **Público:** gestão do suporte

> **Pergunta do desafio:** *Quais características dos chamados estão relacionadas ao aumento do tempo de atendimento e à redução da satisfação dos usuários?*

Todos os números deste relatório foram calculados no notebook [`analise_chamados.ipynb`](../analise_chamados.ipynb), a partir dos 15 chamados da atividade. O dashboard interativo está em [`index.html`](index.html).

---

## 1. Resumo executivo

**Resposta direta:** nesta base, os chamados que mais demoram são **os mesmos** que recebem as piores avaliações (correlação de Spearman entre tempo e satisfação de **−0,979**). Eles têm um perfil claro:

| Característica | Chamados com o perfil | Demais chamados |
|---|---|---|
| **Prioridade Alta** | tempo mediano de **215 min**, satisfação média de **1,83** | Baixa: 32,5 min e satisfação 5; Média: 90 min e satisfação 3,6 |
| **Muitas interações** | correlação com o tempo: ρ = **0,989** | — |
| **Reaberturas** | correlação com a satisfação: ρ = **−0,955**; 2 ou mais reaberturas → satisfação ≤ 2 | sem reabertura → satisfação 4 ou 5 |
| **Categoria Pagamento** | tempo médio de **195 min**, satisfação de **2** | Login: 37,5 min e satisfação 4,75 |
| **Canal Telefone** | tempo médio de **232,5 min**, satisfação de **1,5** | Portal: 32,5 min e satisfação 5 |

**O que isso significa para a gestão:**
- **60%** dos chamados foram reabertos pelo menos uma vez, e **46,67%** passam de 2 h, que adotamos como SLA hipotético.
- O problema está concentrado em um **perfil de chamado crítico**: prioridade Alta, tempo acima de 2 h e, na maioria dos casos, 2 ou mais reaberturas. São 6 dos 15 chamados que disparam o alerta da seção 10.2: 5 de Pagamento ou Sistema (nível Crítico) e 1 de Relatório (1010, nível Atenção).
- **Limite importante:** interações, reaberturas, tempo e satisfação estão todos fortemente correlacionados entre si (|r| > 0,95), e as categorias se sobrepõem (todo chamado por Telefone é de prioridade Alta). Por isso, **não é possível dizer qual característica causa a demora ou a insatisfação**. Os dados mostram associação, não causa, e são apenas 15 registros.

**Recomendações principais** (seção 10): acompanhar taxa de reabertura e interações por chamado como indicadores; alertar a gestão na **segunda reabertura** ou quando um chamado de prioridade Alta passar do SLA; definir **metas de SLA por prioridade**; ampliar a base, com datas reais e o texto dos chamados, antes de qualquer automação.

---

## 2. Dados e tipos de variáveis (questão 1)

A base tem **15 chamados** e 8 colunas da planilha original. A transcrição foi conferida automaticamente: soma dos tempos de 1.885 min e contagens por categoria, prioridade e canal.

| Variável | Tipo | Observação |
|---|---|---|
| `chamado` | Identificador | Não entra em cálculos |
| `categoria` | Categórica nominal | Login, Sistema, Pagamento, Relatório |
| `prioridade` | Categórica **ordinal** | Baixa < Média < Alta |
| `canal` | Categórica nominal | Portal, E-mail, Chat, Telefone |
| `interacoes` | Quantitativa discreta | Contagem |
| `reaberturas` | Quantitativa discreta | Contagem |
| `tempo_min` | Quantitativa contínua | Minutos |
| `satisfacao` | **Ordinal** (1 a 5) | Tratada como numérica nas médias, com ressalva; Spearman é a correlação principal |
| `data_abertura` | Temporal (**simulada**) | Ver aviso abaixo |

> ⚠️ **Datas simuladas.** A planilha não traz a data de abertura, mas a questão 6 pede um gráfico de evolução no tempo. A coluna `data_abertura` foi gerada de forma determinística: 15 dias úteis sorteados entre 03/11/2026 e 28/11/2026, sem o feriado de 20/11, com semente fixa, atribuídos em ordem crescente de número de chamado. **Nenhuma conclusão deste relatório depende dessas datas.**

---

## 3. Distribuição e proporções (questões 2, 3 e 12)

### 3.1 Por categoria e por prioridade

| Categoria | Chamados | % |
|---|---|---|
| Login | 4 | 26,67% |
| Sistema | 4 | 26,67% |
| Pagamento | 4 | 26,67% |
| Relatório | 3 | 20,00% |

| Prioridade | Chamados | % |
|---|---|---|
| Baixa | 4 | 26,67% |
| Média | 5 | 33,33% |
| Alta | 6 | 40,00% |

![Chamados por categoria](../figuras/01_chamados_por_categoria.png)
![Chamados por prioridade](../figuras/02_chamados_por_prioridade.png)

As categorias estão equilibradas. A prioridade **Alta é a maior fatia (40%)**.

### 3.2 Proporções-chave (questão 12)

| Indicador | Chamados | % |
|---|---|---|
| Alta prioridade | 6 | **40,00%** |
| Reabertos (reaberturas ≥ 1) | 9 | **60,00%** |
| Acima de 120 min (SLA hipotético) | 7 | **46,67%** |

**Por que 120 min?** A base não informa a meta real de atendimento. Adotamos 2 h por ser um marco operacional comum, próximo do tempo médio (125,67 min), e por separar bem os grupos: fica acima da mediana da prioridade Média (90 min) e abaixo do menor tempo da Alta (150 min). Os 7 chamados acima do limite são **os 6 de prioridade Alta e 1 de Média** (1011, Pagamento, 130 min).

**Sensibilidade ao limite escolhido:**

| Limite | Acima do limite | % acima | % dentro |
|---|---|---|---|
| 60 min | 10 | 66,67% | 33,33% |
| 120 min | 7 | 46,67% | 53,33% |
| 180 min | 4 | 26,67% | 73,33% |

O resultado depende muito do limite. Por isso, a seção 10.6 propõe metas por prioridade.

---

## 4. Medidas estatísticas do tempo de atendimento (questões 4, 5 e 7)

| Medida | Valor |
|---|---|
| Média | **125,67 min** |
| Mediana | **110 min** |
| Mínimo / máximo | 25 / 280 min |
| Amplitude | 255 min |
| Variância amostral (n − 1) | 7.292,38 min² |
| Desvio-padrão amostral (n − 1) | 85,40 min |
| Coeficiente de variação | 67,95% |
| Q1 / Q3 | 50 / 195 min |
| Intervalo interquartil (IQR) | 145 min |
| Assimetria | 0,46 |
| Curtose (excesso) | −1,12 |
| Moda | não existe (os 15 tempos são distintos) |

![Histograma do tempo de atendimento](../figuras/04_histograma_tempo.png)

**Leitura:**
- A **média supera a mediana** em 15,67 min, e a assimetria é positiva e leve: alguns chamados longos puxam a média para cima. Para descrever o "chamado típico", a mediana (110 min) é mais representativa.
- A variação é alta (CV de 67,95%). A metade central dos chamados vai de 50 a 195 min.
- O histograma mostra 4 chamados abaixo de 50 min, todos de prioridade Baixa, e os demais espalhados de forma quase uniforme até 300 min (curtose negativa). Isso sugere uma **mistura de chamados simples e complexos**, e não um único padrão.
- O teste de Shapiro-Wilk (W = 0,922; p = 0,203) **não rejeita** a normalidade, mas com 15 registros o teste tem baixo poder e não prova que os dados sejam normais. Por cautela, usamos mediana, Spearman e Kruskal-Wallis.
- A moda não informa nada aqui: nenhum tempo se repete.

---

## 5. Evolução no período (questão 6)

> ⚠️ **Datas simuladas.** Este gráfico demonstra a técnica pedida na questão 6. Ele **não deve ser usado** para conclusões sobre tendência, sazonalidade ou volume real.

| Semana (início) | Chamados | Tempo médio (min) |
|---|---|---|
| 02/11 | 4 | 82,50 |
| 09/11 | 4 | 148,75 |
| 16/11 | 3 | 106,67 |
| 23/11 | 4 | 160,00 |

![Evolução semanal (datas simuladas)](../figuras/03_evolucao_semanal_datas_simuladas.png)

O volume fica entre 3 e 4 chamados por semana. O tempo médio semanal oscila conforme a quantidade de chamados de prioridade Alta em cada semana: 1, 2, 1 e 2, respectivamente. Ou seja, a oscilação acompanha o **mix de prioridades** de cada semana. Como as datas são simuladas, não é possível avaliar tendência.

---

## 6. Correlações e padrões (questões 8, 9, 10 e 11)

### 6.1 Tempo por prioridade

| Prioridade | n | Média (min) | Mediana (min) | Mín–máx (min) | Satisfação média | % reabertos |
|---|---|---|---|---|---|---|
| Baixa | 4 | 32,5 | 32,5 | 25–40 | 5,00 | 0% |
| Média | 5 | 93,0 | 90,0 | 60–130 | 3,60 | 60% |
| Alta | 6 | 215,0 | 215,0 | 150–280 | 1,83 | 100% |

![Boxplot do tempo por prioridade](../figuras/05_boxplot_tempo_por_prioridade.png)

Os grupos praticamente não se sobrepõem. O teste de **Kruskal-Wallis** (não paramétrico, escolhido por causa dos grupos pequenos) deu **H = 12,375; p = 0,0021**: as distribuições de tempo diferem entre as prioridades. O teste indica diferença, não causa, e os grupos têm só 4 a 6 chamados.

### 6.2 Interações × tempo e reaberturas × satisfação

![Dispersão interações × tempo](../figuras/06_dispersao_interacoes_tempo.png)

Relação **positiva e muito forte** (r de Pearson = 0,981). Uma reta ilustrativa (tempo ≈ −22,19 + 33,10 × interações; R² = 0,963) indica cerca de 33 min a mais por interação. Ela é **apenas descritiva**: o intercepto negativo não tem sentido prático, e as interações andam junto com as outras variáveis.

![Dispersão reaberturas × satisfação](../figuras/07_dispersao_reaberturas_satisfacao.png)

Relação **negativa e muito forte** (ρ de Spearman = −0,955). Sem reabertura, a satisfação é 4 ou 5; com 1 reabertura, 3 ou 4; com 2, 2; com 3, 1.

### 6.3 Matriz de correlação

| Par de variáveis | Pearson r | Spearman ρ | Leitura |
|---|---|---|---|
| Interações × tempo | 0,981 | 0,989 | forte, positiva |
| Reaberturas × tempo | 0,973 | 0,954 | forte, positiva |
| Interações × reaberturas | 0,963 | 0,959 | forte, positiva |
| Tempo × satisfação | −0,982 | −0,979 | forte, negativa |
| Interações × satisfação | −0,979 | −0,979 | forte, negativa |
| Reaberturas × satisfação | −0,961 | −0,955 | forte, negativa |

Todos os valores-p ficaram abaixo de 10⁻⁷.

![Mapa de correlação (Spearman)](../figuras/08_mapa_correlacao_spearman.png)

> **Ressalva de colinearidade.** Todas as variáveis quantitativas estão fortemente correlacionadas entre si: o menor |r| entre todos os pares, em Pearson e em Spearman, é 0,954. Elas carregam praticamente a mesma informação, então **não é possível separar o efeito de cada uma**. Por isso não foi ajustada uma regressão múltipla, que teria coeficientes instáveis. Uma explicação plausível é que a complexidade do problema gere, ao mesmo tempo, mais interações, mais reaberturas, mais tempo e menos satisfação. Esta base, porém, não permite testar essa hipótese.

### 6.4 Padrões por categoria e canal

| Categoria | n | Tempo médio | Tempo mediano | Satisfação média | % reabertos |
|---|---|---|---|---|---|
| Login | 4 | 37,50 | 32,5 | 4,75 | 0,00% |
| Relatório | 3 | 111,67 | 110,0 | 3,33 | 66,67% |
| Sistema | 4 | 155,00 | 150,0 | 3,00 | 75,00% |
| Pagamento | 4 | 195,00 | 200,0 | 2,00 | 100,00% |

| Canal | n | Tempo médio | Tempo mediano | Satisfação média | % reabertos |
|---|---|---|---|---|---|
| Portal | 4 | 32,50 | 32,5 | 5,00 | 0,00% |
| E-mail | 3 | 98,33 | 90,0 | 3,67 | 66,67% |
| Chat | 4 | 132,50 | 130,0 | 3,00 | 75,00% |
| Telefone | 4 | 232,50 | 235,0 | 1,50 | 100,00% |

**Confusão entre variáveis:** os grupos se sobrepõem.

| Canal × prioridade | Baixa | Média | Alta |
|---|---|---|---|
| Chat | 0 | 2 | 2 |
| E-mail | 0 | 3 | 0 |
| Portal | 4 | 0 | 0 |
| Telefone | 0 | 0 | 4 |

- **Telefone** só aparece com prioridade **Alta** e só com Pagamento (3) ou Sistema (1). **Portal** só aparece com prioridade **Baixa**.
- Pagamento não tem chamado de prioridade Baixa, e Login não tem chamado de prioridade Alta.

Assim, "Telefone é lento" e "Alta prioridade é lenta" descrevem **os mesmos chamados**. Com grupos de 3 a 6, essas comparações **descrevem a base, mas não sustentam conclusões firmes** sobre canal ou categoria isoladamente.

---

## 7. Amostragem e representatividade (questão 13)

Tratando os 15 chamados como população, selecionamos uma amostra de **n = 6** de duas formas, com semente fixa:

| Medida | População | Aleatória simples | Estratificada por prioridade |
|---|---|---|---|
| Tempo médio (min) | 125,67 | 92,50 | 110,00 |
| Tempo mediano (min) | 110,00 | 55,00 | 100,00 |
| % alta prioridade | 40,00 | 33,33 | 33,33 |
| % reabertos | 60,00 | 33,33 | 66,67 |
| Satisfação média | 3,27 | 3,83 | 3,50 |

- A **amostra aleatória simples** pegou 3 dos 4 chamados de prioridade Baixa e, por isso, subestimou bastante o tempo e a taxa de reabertura.
- A **estratificada** garantiu as três prioridades. Pelo arredondamento das cotas (1,6 / 2,0 / 2,4 viraram 2 / 2 / 2), a Alta ficou sub-representada. Ponderando cada estrato pelo seu tamanho na população, a média estimada passa a **121,33 min**, bem perto da real.
- **Repetindo 2.000 sorteios:**

| Método | Média das médias (min) | Desvio-padrão das médias (min) | % a até ±20 min da média real | % sem alguma categoria |
|---|---|---|---|---|
| Aleatória simples | 126,05 | 27,21 | 53,05% | 43,25% |
| Estratificada | 113,30 | 10,68 | 76,05% | 44,05% |
| Estratificada ponderada | 125,45 | 12,29 | 88,70% | 44,05% |

**Conclusão:** com população de 15 e estratos de 4 a 6 casos, **uma amostra de 6 não representa a população de forma confiável**. A estratificação reduz a variação, mas precisa de ponderação, e em cerca de 44% das amostras alguma categoria fica de fora. Para chamados reais, o recomendado é amostrar de uma base grande, estratificada por prioridade, verificando a cobertura de categorias e canais.

---

## 8. Valores atípicos (questão 14)

Aplicamos a regra do IQR (1,5 × IQR) e o z-score (|z| > 3) às quatro variáveis quantitativas.

| Variável | Limites pelo IQR | Mín–máx observado | Atípicos (IQR) | Maior \|z\| |
|---|---|---|---|---|
| Interações | −3,5 a 12,5 | 1–9 | 0 | 1,79 |
| Reaberturas | −3,0 a 5,0 | 0–3 | 0 | 1,76 |
| Tempo (min) | −167,5 a 412,5 | 25–280 | 0 | 1,81 |
| Satisfação | −1,75 a 8,25 | 1–5 | 0 | 1,58 |

**Nenhum valor é atípico** por nenhum dos critérios. A distribuição do tempo é larga (IQR de 145 min), e os tempos altos formam um **grupo** (prioridade Alta), não pontos isolados. Não forçamos atípicos que não existem.

**Casos extremos por combinação:** os chamados **1013** (Sistema, Telefone, 280 min) e **1007** (Pagamento, Telefone, 250 min) reúnem prioridade Alta, 3 reaberturas, 8 a 9 interações e satisfação 1. Logo atrás vêm **1015, 1005 e 1003**, com 2 reaberturas e satisfação 2. Esses são os chamados que a regra de alerta (seção 10.2) precisa capturar.

---

## 9. Conclusões e limitações

**Conclusões:**
1. Tempo de atendimento e satisfação andam em sentidos opostos: atendimentos mais longos estão associados a avaliações piores (ρ = −0,979).
2. Os chamados mais longos e mais mal avaliados são os de **prioridade Alta**, com **mais interações** e **mais reaberturas**, concentrados em **Pagamento/Sistema** e no canal **Telefone**.
3. A **reabertura** é um sinal claro: todos os chamados com 2 ou mais reaberturas tiveram satisfação ≤ 2.
4. A taxa de reabertura (60%) e a proporção acima de 2 h (46,67%) são altas e merecem acompanhamento contínuo.

**Limitações:**
- **n = 15:** grupos de 3 a 6 chamados, testes com baixo poder e estimativas instáveis. Os resultados descrevem esta base e não devem ser extrapolados.
- **Colinearidade e confusão:** não é possível atribuir o efeito a uma variável específica.
- **Associação não é causa:** nenhuma das relações acima foi testada como causal.
- **Datas simuladas:** não há informação temporal real. A seção 5 só demonstra a técnica.
- **Sem texto dos chamados nem dados de equipe:** não foi possível investigar causas operacionais.

---

## 10. Propostas de melhoria do sistema (questão 16)

### 10.1 Novos indicadores (16.1)

| Indicador | Fórmula | Valor atual | Evidência que o justifica |
|---|---|---|---|
| TMA: tempo médio de atendimento | soma(tempo) / nº de chamados | 125,67 min | Variação alta (CV de 67,95%) |
| Tempo mediano | mediana(tempo) | 110 min | Média distorcida por chamados longos |
| Taxa de reabertura | chamados com reaberturas ≥ 1 / nº de chamados | 60,00% | ρ = −0,955 com a satisfação |
| CSAT: satisfação média | soma(satisfação) / nº de chamados | 3,27 | Indicador final de qualidade |
| % CSAT positivo | chamados com satisfação ≥ 4 / nº de chamados | 46,67% | Mais fácil de comunicar que a média de uma escala ordinal |
| % dentro do SLA | chamados com tempo ≤ meta / nº de chamados | 53,33% (meta de 120 min) | 46,67% acima de 2 h |
| Interações por chamado | soma(interações) / nº de chamados | 4,47 | ρ = 0,989 com o tempo |

Taxa de reabertura e interações por chamado podem ser acompanhadas **durante** o atendimento, enquanto ainda dá para agir.

### 10.2 Alertas para chamados críticos (16.2)

**Regra proposta**, com limiares tirados dos dados:
- **Condição A:** prioridade Alta **e** tempo > 120 min (SLA hipotético; todos os 6 chamados de prioridade Alta passaram desse limite).
- **Condição B:** reaberturas ≥ 2 (o Q3 de reaberturas é 2, e todos os chamados com 2 ou mais reaberturas tiveram satisfação ≤ 2).
- **Crítico** = A e B · **Atenção** = só uma das condições.

| Chamado | Categoria | Canal | Tempo (min) | Reaberturas | Satisfação | Alerta |
|---|---|---|---|---|---|---|
| 1013 | Sistema | Telefone | 280 | 3 | 1 | Crítico |
| 1007 | Pagamento | Telefone | 250 | 3 | 1 | Crítico |
| 1015 | Pagamento | Telefone | 220 | 2 | 2 | Crítico |
| 1005 | Sistema | Chat | 210 | 2 | 2 | Crítico |
| 1003 | Pagamento | Telefone | 180 | 2 | 2 | Crítico |
| 1010 | Relatório | Chat | 150 | 1 | 3 | Atenção |

Nesta base, 6 dos 15 chamados disparam o alerta (5 Crítico e 1 Atenção). Com dados reais, a regra deve rodar **durante** o atendimento: escalar o chamado na segunda reabertura e avisar quando um chamado de prioridade Alta atingir 80% do prazo.

### 10.3 Filtros (16.3)

- **Categoria, prioridade e canal:** são as dimensões em que a análise encontrou diferenças de tempo e satisfação (seção 6). Estão implementados no dashboard.
- **Com dados reais:** período (data real de abertura e fechamento), atendente/equipe, situação do chamado (aberto, reaberto, fechado) e nível de alerta.

### 10.4 Dashboards (16.4)

O dashboard entregue ([`index.html`](index.html)) mostra os 7 KPIs (total, TMA, tempo mediano, CSAT, % reabertos, % alta prioridade e % acima do SLA de 120 min), filtros combináveis, os gráficos desta análise (distribuição, evolução semanal com aviso de datas simuladas, histograma, boxplot, as duas dispersões e o mapa de correlação) e a tabela de chamados críticos com a regra da seção 10.2. Ele funciona no celular.

**O que faltaria com dados reais:** atualização automática a partir do sistema de chamados, série temporal com datas verdadeiras, acompanhamento do SLA em tempo real, visão por equipe/atendente e histórico dos indicadores mês a mês.

### 10.5 Classificação automática de chamados (16.5)

- **Abordagem proposta:** na abertura, classificar a **categoria** e sugerir a **prioridade** a partir do texto da descrição (linha de base: TF-IDF + regressão logística), combinado com metadados (canal, cliente, histórico de chamados). A sugestão passa por revisão do atendente até o modelo provar ser confiável.
- **Dados necessários:** centenas a milhares de chamados históricos com texto da descrição e rótulos corretos de categoria e prioridade, além do registro de quem corrigiu a classificação.
- **Por que 15 registros não bastam:** são 3 a 4 exemplos por categoria. Um modelo apenas decoraria os casos, não haveria dados para separar treino e teste nem para estimar o erro, e esta base não tem o texto do chamado, que é o principal insumo da classificação.

### 10.6 Indicadores de SLA (16.6)

**Regra para a meta:** percentil 75 do tempo de cada prioridade, arredondado para cima ao múltiplo de 30 min. Hoje, 13 dos 15 chamados (86,67%) ficam dentro da meta da sua prioridade e, em cada prioridade, pelo menos 75% ficam dentro, porque a meta não é menor que o P75 do grupo: desafiadora, mas viável.

| Prioridade | n | Mediana (min) | P75 (min) | P90 (min) | Máximo (min) | **Meta sugerida** | Dentro da meta hoje |
|---|---|---|---|---|---|---|---|
| Baixa | 4 | 32,5 | 36,25 | 38,5 | 40 | **60 min** | 100,00% |
| Média | 5 | 90,0 | 110,00 | 122,0 | 130 | **120 min** | 80,00% |
| Alta | 6 | 215,0 | 242,50 | 265,0 | 280 | **270 min** | 83,33% |

**Indicadores de SLA propostos:** % dentro da meta por prioridade, tempo até o primeiro atendimento, quantidade de chamados próximos de estourar a meta (a 80% do prazo) e tempo médio de estouro. Uma meta única de 120 min é exigente demais para a prioridade Alta (100% de estouro) e frouxa para a Baixa. Com 4 a 6 chamados por grupo, esses percentis são **ponto de partida** e devem ser recalculados com dados reais.

---

*Relatório gerado a partir de `analise_chamados.ipynb`. Dados da Atividade Integradora II, com datas de abertura simuladas.*
