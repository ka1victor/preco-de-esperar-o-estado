# O preço de esperar o Estado

Código e dados do artigo de Kauã Victor Dias dos Santos (versão de trabalho, outubro de 2026).

Quem ganha uma ação contra o Estado pode receber por duas filas. Até um teto, o pagamento é uma
requisição de pequeno valor (RPV) e sai em cerca de três meses. Acima dele, vira precatório e leva anos.
Quem está logo acima pode abrir mão do que passa do teto e entrar na fila rápida. O trabalho usa
essa escolha para medir quanto as pessoas aceitam perder para não esperar.

![Pagamentos do Paraná por valor, com 776 deles exatamente no teto de 2022](figuras/pico_no_teto.png)

No Paraná, 776 pagamentos saíram por exatamente R$ 20.441,80, o teto de 2022, e poucos logo
acima. A linha tracejada mostra quantos haveria ali sem o teto, pelos anos em que ele já era mais alto.

## Resultados

- **Paraná:** 5.709 pagamentos saíram exatamente no teto do ano, de 2018 a 2025. Em 2021 e 2022, isso
  inclui credores que perderam mais de 13% do que tinham a receber.
- **Santa Catarina:** logo acima do teto, faltam de 39% a 67% dos precatórios que haveria sem a
  renúncia, conforme o grupo de comparação.
- **Tamanho da espera:** não achamos mais renúncia depois que a Emenda Constitucional 136, de 2025,
  alongou as filas.

**Limites:** 59% dos pagamentos no teto do Paraná vêm dos juizados de Curitiba, onde a renúncia pode
ser uma prática do juizado. Sem eles, o resultado de 2021 e 2022 se mantém. A estimativa de 39% em
Santa Catarina não se distingue de zero.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| [`codigo/`](codigo) | dois scripts em Python: a coleta do Paraná e os resultados |
| [`dados/`](dados) | contagens por valor, sem nomes nem números de processo |
| [`figuras/`](figuras) | a figura acima e a tabela de resultados |
| [`docs/`](docs) | [como reproduzir, o que há em cada arquivo e o que ficou de fora](docs/REPRODUCAO.md) |

## Como rodar

```bash
pip install -r requirements.txt
python codigo/resultados.py
```

O script refaz os resultados em segundos, sem baixar nada.

## Fontes

[Secretaria da Fazenda do Paraná](https://rpv.fazenda.pr.gov.br/prpv/publico/transparencia/), Tribunal de
Justiça de Santa Catarina e Procuradoria-Geral do Estado de Santa Catarina. Os registros são públicos, mas
trazem o nome de quem recebeu, e por isso só publicamos contagens.
