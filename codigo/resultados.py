"""Refaz os resultados centrais do artigo a partir das contagens em dados/.

    python codigo/resultados.py

Imprime os números, grava figuras/resultados.csv e a figura do README. Leva segundos.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS, FIGURAS = RAIZ / "dados", RAIZ / "figuras"
VERMELHO, CINZA, CLARO, TEXTO = "#BB3E2A", "#8C8C8C", "#D0D0D0", "#262626"
saida = []


def anota(resultado, valor, casas=2):
    saida.append((resultado, round(float(valor), casas)))


def soma(faixas, coluna, a, b):
    """Soma a coluna entre a e b, com a fração da faixa que cai dentro do intervalo."""
    parte = ((faixas.ate.clip(upper=b) - faixas.de.clip(lower=a)) / (faixas.ate - faixas.de)).clip(0, 1)
    return float((faixas[coluna] * parte)[parte > 0].sum(skipna=False))


def esperado(faixas, teto, ano):
    """RPVs que haveria em cada faixa sem o teto.

    Usa os outros anos em que a faixa inteira cabe sob o teto, na proporção das RPVs
    de R$ 8 mil a R$ 15 mil, que ficam abaixo do teto em todos os anos.
    """
    tab = faixas.pivot(index="de", columns="ano_teto", values="rpvs")
    ref = tab.loc[(tab.index >= 8000) & (tab.index < 15000)].sum()
    fontes = [a for a in range(2019, 2026) if a != ano]
    cabe = pd.DataFrame({a: tab.index + 50 <= teto[a] for a in fontes}, index=tab.index)
    num = (tab[fontes] * cabe).sum(axis=1)
    den = (cabe * ref[fontes]).sum(axis=1)
    return ref[ano] * num / den.where(den > 0)


def parana():
    dist = pd.read_csv(DADOS / "parana_distancia.csv")
    fora = dist[dist.reais_do_teto != 0].rpvs
    anota("RPVs exatamente no teto (tetos de 2018 a 2025)", dist.rpvs[dist.reais_do_teto == 0].iloc[0], 0)
    anota("RPVs em cada valor vizinho, em média", fora.mean())

    resumo = pd.read_csv(DADOS / "parana_no_teto.csv").set_index("ano_teto")
    desde18 = resumo.loc[2018:]
    anota("% das RPVs no teto que vêm dos juizados de Curitiba",
          100 * desde18.dos_juizados_de_curitiba.sum() / desde18.rpvs_no_teto.sum(), 0)
    faixas = pd.read_csv(DADOS / "parana_faixas.csv")
    for ano in (2019, 2020, 2021, 2022):
        f = faixas[faixas.ano_teto == ano].copy()
        f["esperado"] = esperado(faixas, resumo.teto, ano).to_numpy()
        T = resumo.teto[ano]
        for d in (0.10, 0.15):
            anota(f"Teto de {ano}: RPVs no teto / créditos esperados até {d:.0%} acima dele",
                  resumo.rpvs_no_teto[ano] / soma(f, "esperado", T, T * (1 + d)))
        if ano == 2022:
            figura(f, T, resumo.rpvs_no_teto[ano])

    ec = pd.read_csv(DADOS / "parana_ec136.csv").set_index("ano")
    antes = ec.loc[[2024, 2025]].sum()
    r = (ec.no_teto[2026] / ec.logo_abaixo[2026]) / (antes.no_teto / antes.logo_abaixo)
    ep = np.sqrt(1 / ec.no_teto[2026] + 1 / ec.logo_abaixo[2026] + 1 / antes.no_teto + 1 / antes.logo_abaixo)
    anota("EC 136: renúncia em 2026 / renúncia em 2024 e 2025", r)
    anota("EC 136: limite inferior do intervalo de 95%", r * np.exp(-1.96 * ep))
    anota("EC 136: limite superior do intervalo de 95%", r * np.exp(1.96 * ep))


def santa_catarina():
    s = pd.read_csv(DADOS / "santa_catarina_faixas.csv")
    perto = s[(s.de >= 1) & (s.ate <= 1.25)]
    for coluna, nome in (("esperado_todos_com_prioridade", "todos com prioridade"),
                         ("esperado_so_doenca_ou_deficiencia", "só doença ou deficiência"),
                         ("esperado_proprio_grupo", "o próprio grupo, de 2 a 3 vezes o teto"),
                         ("esperado_proprio_grupo_perto", "o próprio grupo, de 1,25 a 2,5 vezes o teto")):
        anota(f"Santa Catarina: % que falta até 25% acima do teto, contra {nome}",
              100 * (1 - perto.sem_prioridade.sum() / perto[coluna].sum()), 0)
    a = pd.read_csv(DADOS / "santa_catarina_acordo.csv")
    a = a[a.fonte == "PGE"]
    anota("Acordo direto, 2018 a 2023: % das propostas no desconto mínimo de 20%",
          100 * a.propostas[np.isclose(a.desagio, a.desagio.min())].sum() / a.propostas.sum(), 0)


def figura(f, teto, no_teto):
    f = f[(f.de >= 10000) & (f.ate <= 23500)].copy()
    f["bloco"] = (f.de // 500) * 500
    b = f.groupby("bloco").agg(rpvs=("rpvs", "sum"), esperado=("esperado", "sum"))
    fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
    ax.bar(b.index + 250, b.rpvs, width=460, color=CLARO)
    acima = b[b.index + 500 > teto]
    ax.step(np.r_[teto, acima.index[1:], acima.index[-1] + 500], np.r_[acima.esperado, acima.esperado.iloc[-1]],
            where="post", color=TEXTO, lw=1.5, ls=(0, (4, 2)))
    ax.bar([teto], [no_teto], width=110, color=VERMELHO)
    ax.text(teto - 200, no_teto, f"{no_teto} pagamentos\nde exatamente R$ 20.441,80,\no teto de 2022",
            ha="right", va="top", color=VERMELHO)
    ax.text(teto + 500, acima.esperado.max() + 45, "o que haveria acima\ndo teto sem ele", color=TEXTO)
    ax.text(10100, b.rpvs.iloc[0] + 45, "pagamentos em cada\nfaixa de R$ 500", color="#595959")
    ax.set_xlabel("Valor do crédito pago pela fila rápida")
    ax.set_ylabel("Pagamentos")
    ax.set_xlim(9700, 24300)
    ax.xaxis.set_major_formatter(lambda v, p: f"R$ {v / 1000:.0f} mil")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E6E6E6", lw=0.6)
    ax.set_axisbelow(True)
    fig.savefig(FIGURAS / "pico_no_teto.png", dpi=200, metadata={"Software": None})


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 10.5, "axes.edgecolor": "#595959"})
    parana()
    santa_catarina()
    tabela = pd.DataFrame(saida, columns=["resultado", "valor"])
    tabela.to_csv(FIGURAS / "resultados.csv", index=False)
    for nome, valor in saida:
        print(f"{valor:>10,.2f}  {nome}")
