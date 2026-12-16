# Testes de autenticação e força bruta — laboratório local

Este repositório reúne um exercício simples sobre força bruta, password spraying e bloqueio de tentativas. A ideia foi reproduzir o comportamento de um formulário de login em um ambiente que não encosta em máquinas ou serviços externos.

## O que foi feito

Foi escrito um pequeno servidor HTTP em Python que fica escutando somente em `127.0.0.1`. O próprio script faz as requisições de login e grava o que recebeu em arquivos CSV, JSON e TXT.

Usei três cenários:

1. **Lista de senhas:** testar uma lista pequena contra uma conta fictícia.
2. **Password spraying:** testar uma única senha fictícia em quatro contas de laboratório.
3. **Proteção por tentativas:** observar o que acontece quando a conta é bloqueada depois de três falhas seguidas.

> **Importante sobre o escopo:** esta execução foi feita com Python e um simulador HTTP local. Não executei Kali Linux, Medusa, Metasploitable 2, DVWA, FTP ou SMB. Portanto, os resultados abaixo são reais para o simulador deste projeto, mas não comprovam testes nesses serviços. O desafio da DIO permite adaptações; se a avaliação exigir especificamente Medusa/FTP/SMB/DVWA, será necessário complementar com uma execução nesse laboratório.

## Por que adaptei o desafio

Durante a preparação, percebi que meu computador não tem recursos suficientes para manter uma máquina virtual com Kali Linux em funcionamento e realizar os testes com o Medusa. Para não deixar de estudar o conteúdo, adaptei a atividade e montei um simulador HTTP em Python, executado diretamente no computador, sem precisar de uma VM.

Fiz essa adaptação com apoio de inteligência artificial, que me ajudou a estruturar o simulador, preparar os cenários e revisar os registros dos testes. A ideia foi reproduzir, de forma didática, a lógica dos cenários propostos no desafio: tentativa de várias senhas para uma conta (brute force), teste de uma mesma senha em várias contas (password spraying) e bloqueio após falhas consecutivas. Depois, o próprio script executa as requisições contra o serviço local e registra as respostas recebidas.

Usei somente contas e senhas fictícias, e o serviço escuta exclusivamente em `127.0.0.1`. Essa simulação reproduz os conceitos e o fluxo de tentativas, mas não é tecnicamente igual a executar o Medusa contra FTP, SMB ou o formulário do DVWA. Esses serviços não foram testados neste ambiente.

Deixei os resultados do simulador e os horários registrados na pasta `results/`. Expliquei a decisão e os limites da adaptação com mais detalhes em [`docs/justificativa-da-adaptacao.md`](docs/justificativa-da-adaptacao.md).

## Como executar

Requisito: Python 3.10 ou superior. Não precisa instalar bibliotecas externas.

Linux/macOS:

```bash
python3 scripts/run_lab.py
```

Windows:

```powershell
py scripts/run_lab.py
```

O programa inicia o servidor em uma porta local aleatória, executa os três cenários, valida os resultados esperados e atualiza os arquivos dentro de `results/`.

## Data e horário da execução

Os relatórios registram o horário local de São Paulo (`America/Sao_Paulo`, UTC−03:00) e o horário UTC. O arquivo `results/attempts.csv` também registra os dois horários em cada requisição. Assim, a diferença de três horas entre os campos é apenas a conversão de fuso, não uma divergência no relógio.

## Resultado da última execução registrada

| Teste | Resultado |
|---|---|
| Lista de senhas para a conta `ana` | A senha de laboratório foi aceita na 4ª tentativa |
| Password spraying | Uma senha foi testada em quatro contas; `bruno` aceitou a senha fictícia |
| Bloqueio | As respostas foram `401, 401, 423, 423`; a conta ficou bloqueada após três falhas |

Os números podem ser conferidos em `results/attempts.csv`. O resumo está em `results/summary.json` e a saída em texto está em `results/execution_report.txt`. Esses arquivos são os registros da execução disponível. Ao rodar o script novamente, os arquivos são atualizados com a nova data e hora. Não incluí captura de tela do Kali/Medusa porque essa VM não foi executada; preferi manter somente evidências correspondentes ao que foi feito.

## O que observei

No primeiro cenário, a lista de teste continha a senha usada pela conta fictícia. Como não havia bloqueio nesse cenário, o script continuou até encontrar a combinação válida.

No password spraying, a mesma senha foi testada uma vez em cada conta. Isso é diferente de testar muitas senhas em um único usuário. O resultado mostrou uma autenticação aceita entre as quatro contas criadas para o exercício.

No último cenário, o simulador foi configurado para bloquear a conta depois de três tentativas erradas. Por isso, a terceira e a quarta requisições receberam HTTP `423`. O código `423` foi escolhido pelo exercício para representar o bloqueio; não significa que todo sistema real responda dessa forma.

## Como reduzir esse risco

- Usar senhas longas e diferentes em cada serviço.
- Habilitar MFA, principalmente em contas administrativas e acessos remotos.
- Aplicar limite de tentativas e atrasos progressivos.
- Monitorar falhas repetidas e tentativas distribuídas entre várias contas.
- Evitar mensagens de login que indiquem se o usuário existe.
- Restringir serviços como FTP e SMB às redes que realmente precisam deles.
- Preferir protocolos criptografados e manter sistemas atualizados.

Um bloqueio muito rígido também pode ser usado para causar indisponibilidade de uma conta. Por isso, é importante definir um tempo de bloqueio e um processo seguro de recuperação.

## Arquivos

```text
.
├── .gitignore
├── LICENSE
├── README.md
├── docs/
│   ├── achados-e-mitigacoes.md
│   ├── justificativa-da-adaptacao.md
│   └── referencia-medusa.md
├── results/
│   ├── attempts.csv
│   ├── execution_report.txt
│   └── summary.json
├── scripts/
│   └── run_lab.py
└── wordlists/
    ├── bruteforce_candidates.txt
    ├── spraying_candidate.txt
    └── spraying_users.txt
```

As wordlists contêm apenas nomes e senhas fictícios usados pelo simulador. Não coloque credenciais reais neste repositório.

## Limitações

Este exercício não mede a segurança de um servidor FTP, SMB ou de uma aplicação DVWA. Também não testa o funcionamento do Medusa. O script foi feito para mostrar, de forma local e reproduzível, a lógica dos três cenários e o efeito de uma regra simples de bloqueio.

Deixei em [`docs/referencia-medusa.md`](docs/referencia-medusa.md) algumas anotações para uma possível continuação do laboratório com Kali e Medusa. Os comandos desse arquivo são referências e não fazem parte dos resultados registrados.

## Referências consultadas

- [Kali Linux — Medusa](https://www.kali.org/tools/medusa/)
- [Medusa — documentação](https://jmk-foofus.github.io/medusa/medusa.html)
- [DVWA — projeto oficial](https://github.com/digininja/DVWA)
- [Rapid7 — Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2/)
- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
