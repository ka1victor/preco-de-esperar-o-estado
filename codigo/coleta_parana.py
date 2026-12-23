"""Baixa as RPVs pagas pelo Paraná e grava só contagens em dados/.

O portal devolve nome do beneficiário e número do processo. O script lê a resposta
na memória, guarda valor, data, tipo e foro, e não grava mais nada em disco.

    python codigo/coleta_parana.py                    # 2019 a 2025 (e jan. a set. de 2026)
    python codigo/coleta_parana.py --pasta CAMINHO    # lê rpv_pr_AAAA.json já baixados
"""
import argparse
import calendar
import json
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

DADOS = Path(__file__).resolve().parent.parent / "dados"
API = "https://rpv.fazenda.pr.gov.br/prpv/api/v1/rpv/consulta-portal-transparencia"
TELA = "https://rpv.fazenda.pr.gov.br/prpv/publico/transparencia/"

# Lei estadual 18.664/2015: R$ 15 mil, corrigidos pelo IPCA-E todo 1º de janeiro
TETO = {2016: 15000.00, 2017: 15987.00, 2018: 16455.42, 2019: 17090.69, 2020: 17759.48,
        2021: 18510.25, 2022: 20441.80, 2023: 21648.08, 2024: 22668.94, 2025: 23735.89,
        2026: 24782.81}
JUIZADOS = "0182"   # foro dos juizados de Curitiba
CUSTAS = 2          # tpRPV das custas, que nenhum credor escolhe
DEFASAGEM = 3       # meses entre a conta do valor e o pagamento
PASSO = 50          # largura das faixas de valor, em reais


def reduz(registros):
    """Fica só com o que a análise usa. Nome e número do processo são descartados aqui."""
    linhas = []
    for r in registros:
        digitos = "".join(c for c in (r.get("nrProcessoFmt") or "") if c.isdigit())
        linhas.append((r.get("vlrBruto"), (r.get("dtPgtoFmt") or "").strip(), r.get("tpRPV"),
                       digitos[16:20] if len(digitos) == 20 else ""))
    return linhas


def baixa(ano, mes):
    fim = calendar.monthrange(ano, mes)[1]
    url = f"{API}?dtPgtoIni={ano}{mes:02d}01&dtPgtoFim={ano}{mes:02d}{fim}"
    pedido = urllib.request.Request(url, headers={"Accept": "application/json", "Referer": TELA})
    with urllib.request.urlopen(pedido, timeout=300) as resposta:
        registros = json.load(resposta)
    time.sleep(1.1)
    return reduz(registros)


def carrega(pasta):
    linhas = []
    for ano in range(2019, 2027):
        if pasta:
            arquivo = Path(pasta) / f"rpv_pr_{ano}.json"
            if arquivo.exists():
                linhas += reduz(json.loads(arquivo.read_text(encoding="utf-8")))
            continue
        for mes in range(1, 10 if ano == 2026 else 13):
            linhas += baixa(ano, mes)
            print(f"{ano}-{mes:02d} baixado")
    d = pd.DataFrame(linhas, columns=["valor", "data", "tipo", "foro"])
    d["valor"] = pd.to_numeric(d.valor, errors="coerce")
    d["data"] = pd.to_datetime(d.data, format="%d/%m/%Y", errors="coerce")
    d = d[(d.valor > 0) & d.data.notna() & (d.tipo != CUSTAS)].copy()
    d["ano"] = d.data.dt.year
    d["cent"] = (d.valor * 100).round().astype("int64")
    return d


def atribui_teto(d):
    """Teto que valia na conta do valor. No teto exato, o próprio valor diz o ano."""
    exato = d.cent.map({round(v * 100): a for a, v in TETO.items()})
    d["no_teto"] = exato.notna() & (exato <= d.ano)
    estimado = (d.data - pd.DateOffset(months=DEFASAGEM)).dt.year
    # um valor só pode ter sido fixado sob um teto que o comporte
    anos, tetos = np.array(list(TETO)), np.array(list(TETO.values()))
    pos = np.searchsorted(tetos, d.valor.to_numpy())
    primeiro = pd.Series(np.where(pos < len(anos), anos[np.minimum(pos, len(anos) - 1)], 9999), index=d.index)
    cabe = primeiro <= d.ano
    ano_teto = np.where(cabe, np.maximum(estimado, primeiro), estimado)
    d["ano_teto"] = np.where(d.no_teto, exato, ano_teto).astype(int)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", help="pasta com rpv_pr_AAAA.json já baixados")
    d = atribui_teto(carrega(ap.parse_args().pasta))
    ate25 = d[d.ano <= 2025]

    # quantas RPVs saem a cada distância do teto, em reais inteiros
    conta = ate25.cent.value_counts()
    dist = [(k, sum(int(conta.get(round(TETO[a] * 100) + 100 * k, 0)) for a in range(2018, 2026)))
            for k in range(-300, 301)]
    pd.DataFrame(dist, columns=["reais_do_teto", "rpvs"]).to_csv(DADOS / "parana_distancia.csv", index=False)

    # pagamentos no teto antigo e no novo, por mês desde a virada do ano
    mes = ate25.data.dt.to_period("M")
    virada = []
    for k in range(-6, 13):
        novo = velho = 0
        for a in range(2020, 2026):
            c = ate25.loc[mes == pd.Period(f"{a}-01", "M") + k, "cent"]
            novo += int((c == round(TETO[a] * 100)).sum())
            velho += int((c == round(TETO[a - 1] * 100)).sum())
        virada.append((k, velho, novo))
    pd.DataFrame(virada, columns=["meses_desde_janeiro", "teto_antigo", "teto_novo"]).to_csv(
        DADOS / "parana_virada.csv", index=False)

    # RPVs no teto e fora dele, por ano do teto
    x = ate25[ate25.ano_teto.between(2016, 2025)]
    no_teto = x[x.no_teto].groupby("ano_teto").size()
    juizados = x[x.no_teto & (x.foro == JUIZADOS)].groupby("ano_teto").size()
    pd.DataFrame({"ano_teto": list(range(2016, 2026)), "teto": [TETO[a] for a in range(2016, 2026)],
                  "rpvs_no_teto": [int(no_teto.get(a, 0)) for a in range(2016, 2026)],
                  "dos_juizados_de_curitiba": [int(juizados.get(a, 0)) for a in range(2016, 2026)]}).to_csv(
        DADOS / "parana_no_teto.csv", index=False)
    bordas = np.arange(6000, 24000 + PASSO, PASSO)
    faixas = pd.concat([pd.DataFrame({
        "ano_teto": a, "de": bordas[:-1], "ate": bordas[1:],
        "rpvs": np.histogram(x.loc[(x.ano_teto == a) & ~x.no_teto, "valor"], bins=bordas)[0]})
        for a in range(2016, 2026)])
    faixas.to_csv(DADOS / "parana_faixas.csv", index=False)

    # janeiro a setembro, sem o foro central de Curitiba, para o teste da EC 136/2025
    if (d.ano == 2026).any():
        y = d[(d.data.dt.month <= 9) & (d.foro != "0004")]
        z = y.valor / y.ano_teto.map(TETO)
        ec = [(a, int(y[y.ano == a].no_teto.sum()),
               int(((y.ano == a) & ~y.no_teto & z.between(0.85, 0.99)).sum())) for a in range(2023, 2027)]
        pd.DataFrame(ec, columns=["ano", "no_teto", "logo_abaixo"]).to_csv(DADOS / "parana_ec136.csv", index=False)
    print(f"{len(ate25):,} RPVs de 2019 a 2025, sem custas; arquivos em {DADOS}")


if __name__ == "__main__":
    main()
