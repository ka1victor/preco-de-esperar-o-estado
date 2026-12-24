# Como reproduzir

```bash
pip install -r requirements.txt
python codigo/resultados.py          # segundos, sem rede
python codigo/coleta_parana.py       # opcional: refaz dados/parana_*.csv a partir do portal
```

`resultados.py` grava `figuras/resultados.csv`, com cada número e o nome dele, e a figura do README.

`coleta_parana.py` faz um pedido por mês ao portal da Secretaria da Fazenda. O portal devolve o nome de
quem recebeu e o número do processo. O script usa do número só o código do foro, soma tudo em contagens e não
grava os registros. Se o portal tiver incluído ou corrigido pagamentos desde outubro de 2026, as
contagens mudam um pouco.

## Os arquivos de `dados/`

| Arquivo | Cada linha é |
|---|---|
| `parana_distancia.csv` | uma distância ao teto, de −300 a +300 reais, com o número de RPVs pagas nesse valor exato (tetos de 2018 a 2025 somados) |
| `parana_no_teto.csv` | um ano de teto, com o valor dele, as RPVs pagas exatamente nesse valor e quantas delas vêm dos juizados de Curitiba |
| `parana_faixas.csv` | uma faixa de R$ 50 em um ano de teto, com as RPVs fora do teto |
| `parana_virada.csv` | um mês antes ou depois de janeiro, com as RPVs no teto antigo e no novo |
| `parana_ec136.csv` | um ano, de janeiro a setembro, com as RPVs no teto e as que ficam entre 85% e 99% dele, sem o foro central de Curitiba |
| `santa_catarina_faixas.csv` | uma faixa de valor, em múltiplos do teto, com os precatórios de credores sem prioridade e o número esperado em cada comparação |
| `santa_catarina_acordo.csv` | um desconto em um edital de acordo direto do Estado, com o número de propostas |

## Como ler as contas

**Quanto os credores perderam no Paraná.** O teto sobe todo ano, e uma dívida de R$ 21 mil fica acima dele em
2022 e abaixo em 2023. Os anos em que ela cabe sob o teto dizem quantas haveria sem ele. Em 2022, os
pagamentos no teto são 2,06 vezes todos os créditos que haveria até 15% acima dele. Mesmo que todos esses
credores tivessem renunciado, sobraria gente no teto. Essas pessoas vinham de mais longe e perderam mais de 13%
do crédito, porque quem tem 115 e recebe 100 perde 13%. Em 2019 a razão fica abaixo de 1, e em 2020 ela não se
separa de 1 com segurança. O resultado vale para 2021 e 2022.

**Quantos precatórios faltam em Santa Catarina.** Idosos, doentes e pessoas com deficiência recebem antes e quase
não têm motivo para renunciar. Eles mostram como os valores se distribuiriam sem a renúncia. Contra todos eles, faltam 62%
dos precatórios até 25% acima do teto. Contra só doentes e pessoas com deficiência, faltam 39%, e o intervalo de confiança
inclui zero. Contra os próprios credores sem prioridade, com a conta feita de 2 a 3 vezes o teto, faltam 67%. Com a
conta feita de 1,25 a 2,5 vezes o teto, faltam 23%. Essa última subestima o buraco, porque ainda há
renúncia nessa faixa, e o artigo não a traz.

**O efeito da EC 136/2025.** De janeiro a setembro de 2026, a renúncia foi 0,84 vez a de 2024 e 2025, com
intervalo de 95% de 0,72 a 0,98. Antes de olhar os pagamentos de 2026, previmos um aumento de pelo menos 15%.
A previsão falhou.

## O que não dá para refazer aqui

- as contagens de Santa Catarina, porque os registros têm nome e a coleta não está no repositório;
- o resultado do Paraná sem os juizados de Curitiba (1,24 a 2,74 em 2021 e 1,26 a 2,12 em 2022, na razão até
  15% acima do teto, com 95% de confiança);
- os intervalos de confiança por vara e por foro, a robustez, a análise de idade e o teste de Florianópolis.
