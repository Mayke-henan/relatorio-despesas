import os
import subprocess
import sys
from tkinter import filedialog, messagebox

import customtkinter as ctk

from relatorio import brl, gerar_relatorio, ler_despesas, resumir

# Mude as cores aqui: (tema claro, tema escuro)
FUNDO = ("#eef2f0", "#101816")
CARTAO = ("#ffffff", "#1a2522")
DESTAQUE = ("#0f766e", "#2dd4bf")
SUAVE = ("#5b6b67", "#93a6a1")
TEXTO_BOTAO = ("#ffffff", "#062b26")


def fonte(tamanho, negrito=False):
    return ctk.CTkFont(size=tamanho, weight="bold" if negrito else "normal")


class App(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=FUNDO)
        self.title("Relatório de despesas")
        self.geometry("640x680")
        self.minsize(520, 520)
        self.pasta = None

        ctk.CTkLabel(self, text="Total gasto", text_color=SUAVE, font=fonte(14)).pack(
            anchor="w", padx=28, pady=(24, 0))
        self.total = ctk.CTkLabel(self, text=brl(0), font=fonte(44, True))
        self.total.pack(anchor="w", padx=28)

        self.lista = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.lista.pack(fill="both", expand=True, padx=16, pady=12)
        ctk.CTkLabel(self.lista, text="Escolha um arquivo CSV pra ver seus gastos.",
                     text_color=SUAVE, font=fonte(15)).pack(pady=80)

        rodape = ctk.CTkFrame(self, fg_color="transparent")
        rodape.pack(fill="x", padx=28, pady=(0, 22))
        ctk.CTkButton(rodape, text="Escolher CSV", height=42, font=fonte(15, True),
                      fg_color=DESTAQUE, text_color=TEXTO_BOTAO,
                      hover_color=("#115e59", "#5eead4"),
                      command=self.escolher).pack(side="left")
        self.abrir = ctk.CTkButton(rodape, text="Abrir pasta do resultado", height=42,
                                   fg_color=CARTAO, text_color=DESTAQUE,
                                   hover_color=FUNDO, state="disabled",
                                   command=self.abrir_pasta)
        self.abrir.pack(side="right")

    def escolher(self):
        caminho = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if caminho:
            self.carregar(caminho)

    def carregar(self, caminho):
        try:
            _, self.pasta = gerar_relatorio(caminho)
            total, categorias, meses = resumir(ler_despesas(caminho))
        except Exception as erro:
            messagebox.showerror("Não deu pra gerar o relatório", str(erro))
            return
        self.total.configure(text=brl(total))
        for item in self.lista.winfo_children():
            item.destroy()
        self.secao("Por categoria", categorias)
        self.secao("Por mês", meses)
        self.abrir.configure(state="normal")

    def secao(self, titulo, dados):
        cartao = ctk.CTkFrame(self.lista, fg_color=CARTAO, corner_radius=14)
        cartao.pack(fill="x", padx=8, pady=8)
        ctk.CTkLabel(cartao, text=titulo, font=fonte(16, True)).pack(
            anchor="w", padx=18, pady=(14, 4))
        maior = max(dados.max(), 1)
        for nome, valor in dados.items():
            linha = ctk.CTkFrame(cartao, fg_color="transparent")
            linha.pack(fill="x", padx=18, pady=(4, 0))
            ctk.CTkLabel(linha, text=str(nome)).pack(side="left")
            ctk.CTkLabel(linha, text=brl(valor)).pack(side="right")
            barra = ctk.CTkProgressBar(cartao, height=8, progress_color=DESTAQUE)
            barra.set(max(valor, 0) / maior)
            barra.pack(fill="x", padx=18, pady=(0, 4))
        ctk.CTkFrame(cartao, height=10, fg_color="transparent").pack()

    def abrir_pasta(self):
        if sys.platform == "win32":
            os.startfile(self.pasta)
        else:
            comando = "open" if sys.platform == "darwin" else "xdg-open"
            ambiente = dict(os.environ)
            ambiente.pop("LD_LIBRARY_PATH", None)
            subprocess.Popen([comando, str(self.pasta)], env=ambiente)


if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    App().mainloop()
