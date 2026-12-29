# Relatório de despesas

Lê um CSV (`data,descricao,categoria,valor`) e gera totais, gráfico e planilha Excel.

## Baixar e usar
Na página **Releases**, baixe o arquivo do seu sistema. No Windows, abra o `.exe`. No Linux, extraia o `.tar.gz` e abra o `relatorio`. No Mac, extraia e abra o `relatorio.app`.

## Rodar (fish)

    sudo pacman -S tk
    python -m venv .venv
    source .venv/bin/activate.fish
    pip install -r requirements.txt
    python app.py

