# Por que adaptei o desafio

Durante a preparação do projeto, percebi que meu computador não tem recursos suficientes para manter uma máquina virtual com Kali Linux em funcionamento e executar os testes com o Medusa. Como não conseguiria montar esse ambiente de forma adequada, procurei uma alternativa para praticar os conceitos estudados.

Optei por criar um simulador HTTP em Python, executado diretamente no computador, sem máquina virtual e sem bibliotecas externas. Com ele, consegui trabalhar três situações relacionadas ao desafio:

- testar uma lista pequena de senhas contra uma conta fictícia;
- testar a mesma senha fictícia em várias contas (password spraying);
- observar o bloqueio de uma conta depois de tentativas incorretas consecutivas.

O serviço de teste fica restrito ao endereço local `127.0.0.1`. As contas e senhas utilizadas são fictícias e foram criadas somente para essa demonstração.

## O que esta adaptação demonstra

A simulação ajuda a visualizar como funcionam tentativas repetidas de autenticação, como o password spraying se diferencia do brute force direcionado a uma conta e como um limite de tentativas pode reduzir esse risco.

Os resultados estão registrados em `results/attempts.csv`, `results/summary.json` e `results/execution_report.txt`.

## Limitações

Esta adaptação não equivale à execução do desafio original com Kali Linux e Medusa. Não foram realizados testes em FTP, SMB, DVWA ou Metasploitable 2. Os resultados publicados são somente os observados no simulador HTTP local em Python.

Também não foi incluída captura de tela de uma execução no Kali, pois esse ambiente não foi montado. Para não criar uma evidência que não corresponde ao que foi feito, mantive os registros reais da simulação em formato de relatório, CSV e JSON.

Se houver disponibilidade de um computador com recursos para executar as máquinas virtuais, o laboratório poderá ser complementado posteriormente com os testes específicos de FTP, SMB e DVWA.
