from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

COLUNAS = {"data", "descricao", "categoria", "valor"}


def brl(valor):
    texto = f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))
    return f"R$ {texto}"


def ler_despesas(caminho):
    df = pd.read_csv(caminho, encoding="utf-8-sig")
    faltando = COLUNAS - set(df.columns)
    if faltando:
        raise ValueError(f"Faltam colunas no CSV: {', '.join(sorted(faltando))}")
    if df.empty:
        raise ValueError("O CSV não tem nenhuma despesa.")
    if df[list(COLUNAS)].isna().any().any():
        raise ValueError("O CSV tem campos vazios.")
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d")
    df["valor"] = pd.to_numeric(df["valor"])
    return df


def resumir(df):
    total = df["valor"].sum()
    por_categoria = df.groupby("categoria")["valor"].sum().sort_values(ascending=False)
    por_mes = df.groupby(df["data"].dt.strftime("%Y-%m").rename("mes"))["valor"].sum()
    return total, por_categoria, por_mes


def gerar_relatorio(caminho, pasta_saida=None):
    caminho = Path(caminho)
    pasta = Path(pasta_saida) if pasta_saida else caminho.parent / "resultado"
    pasta.mkdir(parents=True, exist_ok=True)

    df = ler_despesas(caminho)
    total, por_categoria, por_mes = resumir(df)

    figura = Figure(figsize=(8, 5))
    eixo = figura.subplots()
    eixo.bar(por_categoria.index, por_categoria.values)
    eixo.set_title("Total por categoria")
    eixo.set_ylabel("R$")
    figura.tight_layout()
    figura.savefig(pasta / "grafico.png", dpi=120)

    with pd.ExcelWriter(pasta / "relatorio.xlsx") as excel:
        por_categoria.to_excel(excel, sheet_name="Por categoria")
        por_mes.to_excel(excel, sheet_name="Por mês")
        df.assign(data=df["data"].dt.date).to_excel(excel, sheet_name="Despesas", index=False)

    linhas = [f"Total gasto: {brl(total)}", "", "Por categoria:"]
    linhas += [f"  {nome}: {brl(v)}" for nome, v in por_categoria.items()]
    linhas += ["", "Por mês:"]
    linhas += [f"  {mes}: {brl(v)}" for mes, v in por_mes.items()]
    return "\n".join(linhas), pasta


if __name__ == "__main__":
    texto, pasta = gerar_relatorio(Path(__file__).with_name("despesas.csv"))
    print(texto)
    print(f"\nArquivos salvos em {pasta}")
