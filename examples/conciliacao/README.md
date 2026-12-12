# Conciliação bancária em português europeu

Em oito pagamentos fictícios, o sistema propõe duas correspondências, encaminha cinco para revisão e deixa um movimento sem candidato. Os movimentos M03 e M04 têm a mesma referência, montante e fornecedor. Ambos obtêm 100 pontos para a fatura F04. Como não é possível atribuir a mesma fatura aos dois pagamentos com segurança, os dois ficam para revisão.

![Resultados da demonstração com oito movimentos fictícios](amostra.png)

## Experimentar

Descarregue [amostra.html](amostra.html) e abra o ficheiro localmente. Selecione **Sem candidato** e depois **Ver rascunho**. O texto é apenas uma sugestão para o contabilista. Não é enviado qualquer email.

Para reproduzir os resultados nesta pasta com Python 3.9 ou superior, execute os dois comandos seguintes. Não são necessárias bibliotecas externas.

```sh
python3 -m unittest -v
python3 conciliar.py > relatorio.html
```

## Critérios

Os dois CSV usam UTF-8, ponto e vírgula, datas ISO e duas casas decimais. Os montantes são processados em cêntimos. Só são considerados pagamentos a fornecedores, com valores positivos e identificadores únicos por ficheiro.

1. Exigir a mesma entidade e moeda. O nome da entidade é normalizado quanto a maiúsculas, espaços e composição Unicode.
2. Considerar um candidato se a referência coincidir ou se o valor for igual e a fatura tiver sido emitida entre 0 e 31 dias antes do pagamento.
3. Atribuir 40 pontos à referência, 40 ao montante e 20 à data. Uma proposta exige 100 pontos e uma relação inequívoca de um para um. A pontuação é uma regra de triagem, sem interpretação estatística.
4. Encaminhar as restantes opções para revisão humana. A ausência de candidato pode resultar de uma diferença na grafia do nome. É necessário confirmar a falta de um documento antes de o solicitar.

## Limites

Demonstração independente da TraceCraft com dados fictícios, desenvolvida com assistência de IA para propostas de trabalho. Não contém dados de clientes. Não trata recebimentos, repartições, conversões cambiais ou notas de crédito. Não acede a bancos ou correio eletrónico, não regista decisões e não efetua lançamentos. O relatório reproduz os dados fornecidos. Use apenas dados fictícios nesta amostra.

## English summary

Offline Python example for reviewing outgoing payments against supplier invoices. The report keeps ambiguous and competing matches in a manual queue. The included files are synthetic. This is a self-directed portfolio sample, with no claim of a client deployment.
