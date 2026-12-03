"""Carga, validação e data de abertura simulada da base de chamados.

Atividade Integradora II — UC Ciência de Dados (SENAI Antonio Adolpho Lobbe).

Uso:
    python src/dados.py

O script:
1. lê data/chamados.csv (ou cria o arquivo a partir dos dados embutidos, se ele
   não existir);
2. confere a transcrição com asserts (totais, contagens e medidas conhecidas);
3. gera a coluna data_abertura de forma determinística (DATAS SIMULADAS) e
   salva a base completa em data/chamados_com_data.csv, sem alterar o original.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# Pastas do projeto (o arquivo fica em src/, a raiz é o diretório acima)
RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_BASE = RAIZ / "data" / "chamados.csv"
CAMINHO_COM_DATA = RAIZ / "data" / "chamados_com_data.csv"

COLUNAS = [
    "chamado", "categoria", "prioridade", "canal",
    "interacoes", "reaberturas", "tempo_min", "satisfacao",
]

# Os 15 chamados da atividade, transcritos exatamente como no enunciado
DADOS_EMBUTIDOS = [
    (1001, "Login", "Baixa", "Portal", 2, 0, 35, 5),
    (1002, "Sistema", "Média", "E-mail", 4, 1, 90, 4),
    (1003, "Pagamento", "Alta", "Telefone", 7, 2, 180, 2),
    (1004, "Login", "Baixa", "Portal", 1, 0, 25, 5),
    (1005, "Sistema", "Alta", "Chat", 6, 2, 210, 2),
    (1006, "Relatório", "Média", "E-mail", 3, 0, 75, 4),
    (1007, "Pagamento", "Alta", "Telefone", 8, 3, 250, 1),
    (1008, "Login", "Média", "Chat", 3, 0, 60, 4),
    (1009, "Sistema", "Baixa", "Portal", 2, 0, 40, 5),
    (1010, "Relatório", "Alta", "Chat", 5, 1, 150, 3),
    (1011, "Pagamento", "Média", "E-mail", 5, 1, 130, 3),
    (1012, "Login", "Baixa", "Portal", 1, 0, 30, 5),
    (1013, "Sistema", "Alta", "Telefone", 9, 3, 280, 1),
    (1014, "Relatório", "Média", "Chat", 4, 1, 110, 3),
    (1015, "Pagamento", "Alta", "Telefone", 7, 2, 220, 2),
]

# Prioridade é ordinal: Baixa < Média < Alta
ORDEM_PRIORIDADE = ["Baixa", "Média", "Alta"]

# Parâmetros da data simulada (questão 6)
SEMENTE_DATAS = 20261203
INICIO_PERIODO = "2026-11-03"
FIM_PERIODO = "2026-11-28"
FERIADOS = ["2026-11-20"]  # Dia Nacional de Zumbi e da Consciência Negra


def base_embutida() -> pd.DataFrame:
    """Monta o DataFrame a partir dos dados escritos no código."""
    return pd.DataFrame(DADOS_EMBUTIDOS, columns=COLUNAS)


def carregar_chamados(caminho: Path = CAMINHO_BASE) -> pd.DataFrame:
    """Lê a base de chamados; se o CSV não existir, cria a partir dos dados embutidos."""
    caminho = Path(caminho)
    if not caminho.exists():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        base_embutida().to_csv(caminho, index=False, encoding="utf-8")
    df = pd.read_csv(caminho, encoding="utf-8")
    return df


def validar_base(df: pd.DataFrame) -> None:
    """Confere a transcrição. Qualquer divergência interrompe a execução."""
    assert list(df.columns[:8]) == COLUNAS, "Colunas diferentes do esperado"
    assert len(df) == 15, "A base deve ter 15 chamados"
    assert df["chamado"].is_unique, "Há número de chamado repetido"

    # A base lida tem que ser idêntica aos dados embutidos
    pd.testing.assert_frame_equal(
        df[COLUNAS].reset_index(drop=True), base_embutida(), check_dtype=False
    )

    t = df["tempo_min"]
    assert t.sum() == 1885, "Soma de tempo_min diferente de 1885"
    assert round(t.mean(), 2) == 125.67, "Média de tempo_min diferente de 125,67"
    assert t.median() == 110, "Mediana de tempo_min diferente de 110"
    assert t.min() == 25 and t.max() == 280, "Mínimo/máximo de tempo_min incorretos"

    assert df["categoria"].value_counts().to_dict() == {
        "Login": 4, "Sistema": 4, "Pagamento": 4, "Relatório": 3
    }, "Contagem por categoria incorreta"
    assert df["prioridade"].value_counts().to_dict() == {
        "Alta": 6, "Média": 5, "Baixa": 4
    }, "Contagem por prioridade incorreta"
    assert df["canal"].value_counts().to_dict() == {
        "Portal": 4, "Telefone": 4, "Chat": 4, "E-mail": 3
    }, "Contagem por canal incorreta"

    assert (df["reaberturas"] >= 1).sum() == 9, "Deveria haver 9 chamados reabertos"
    assert (t > 120).sum() == 7, "Deveria haver 7 chamados com tempo > 120 min"


def dias_uteis_periodo() -> pd.DatetimeIndex:
    """Dias úteis (seg-sex) do período, sem o feriado nacional de 20/11."""
    dias = pd.bdate_range(INICIO_PERIODO, FIM_PERIODO)
    return dias[~dias.isin(pd.to_datetime(FERIADOS))]


def adicionar_data_abertura(df: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta data_abertura SIMULADA, de forma determinística.

    Sorteia 15 dias úteis distintos entre 03/11/2026 e 28/11/2026 (semente
    fixa), ordena as datas e as atribui em ordem crescente de número de
    chamado (ID maior = aberto depois). As datas não vêm da planilha original:
    servem apenas para cumprir a questão 6.
    """
    dias = dias_uteis_periodo()
    rng = np.random.default_rng(SEMENTE_DATAS)
    sorteados = np.sort(rng.choice(dias.values, size=len(df), replace=False))

    completo = df.sort_values("chamado").reset_index(drop=True).copy()
    completo["data_abertura"] = pd.to_datetime(sorteados)

    # Checagens da coluna simulada
    assert completo["data_abertura"].is_monotonic_increasing
    assert completo["data_abertura"].dt.day_of_week.lt(5).all(), "Data em fim de semana"
    assert not completo["data_abertura"].isin(pd.to_datetime(FERIADOS)).any()
    return completo


def preparar_tipos(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica os tipos usados na análise (prioridade como categórica ordenada)."""
    df = df.copy()
    df["prioridade"] = pd.Categorical(
        df["prioridade"], categories=ORDEM_PRIORIDADE, ordered=True
    )
    if "data_abertura" in df.columns:
        df["data_abertura"] = pd.to_datetime(df["data_abertura"])
    return df


def main() -> None:
    df = carregar_chamados()
    validar_base(df)
    print(f"Base validada: {len(df)} chamados, todas as checagens passaram.")

    completo = adicionar_data_abertura(df)
    completo.to_csv(
        CAMINHO_COM_DATA, index=False, encoding="utf-8", date_format="%Y-%m-%d"
    )
    print(f"Dias úteis disponíveis no período: {len(dias_uteis_periodo())}")
    print(f"Base completa (datas simuladas) salva em: {CAMINHO_COM_DATA.relative_to(RAIZ)}")
    print(completo[["chamado", "data_abertura"]].to_string(index=False))


if __name__ == "__main__":
    main()
