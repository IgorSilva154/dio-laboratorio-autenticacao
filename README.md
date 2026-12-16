# Laboratório de testes de autenticação

Projeto desenvolvido como atividade prática de estudos em segurança da informação, com foco em tentativas automatizadas de autenticação, brute force, password spraying e medidas de proteção.

## Sobre o projeto

A proposta é entender como tentativas repetidas de autenticação podem comprometer contas com senhas fracas e como controles simples podem reduzir esse risco.

**Importante sobre o escopo:** este repositório contém uma simulação local em Python, executada contra um serviço HTTP de teste em `127.0.0.1`. Não foi realizado pentest contra FTP, SMB, DVWA ou Metasploitable 2, e os resultados deste projeto não devem ser interpretados como saída do Medusa. A ferramenta Medusa é abordada como referência de estudo, mas não foi utilizada nesta execução.

## Ambiente utilizado

- Python 3
- Serviço HTTP de laboratório executado localmente
- Dados fictícios, sem uso de contas ou credenciais reais
- Fuso horário dos registros: America/Sao_Paulo (UTC-03:00)

O teste fica restrito ao computador local e não deve ser adaptado para alvos sem autorização.

## O que foi testado

1. Tentativas de autenticação com uma lista pequena de senhas fictícias.
2. Simulação de password spraying, usando uma senha de teste em diferentes contas fictícias.
3. Verificação de um mecanismo de bloqueio após um número definido de falhas.

## Resultados

Os resultados efetivos da execução estão nos arquivos da pasta `results/`:

- `execution_report.txt`: resumo em texto.
- `summary.json`: resumo estruturado.
- `attempts.csv`: histórico de tentativas.

Os horários são registrados com fuso horário explícito. Os números apresentados nesses arquivos correspondem somente ao simulador local.

## Estrutura

```text
.
├── README.md
├── simulator/
│   └── (código do simulador)
├── wordlists/
│   └── (listas fictícias de teste)
└── results/
    ├── execution_report.txt
    ├── summary.json
    └── attempts.csv
```

## Medidas de proteção discutidas

- Aplicar política de senhas fortes e únicas.
- Habilitar MFA sempre que possível.
- Limitar a taxa de tentativas de autenticação.
- Aplicar bloqueio temporário ou atraso progressivo após falhas.
- Monitorar e registrar tentativas de login.
- Evitar reutilização de senhas entre serviços.
- Restringir serviços administrativos à rede necessária.

## Conclusão

A simulação demonstra, em um ambiente controlado, a importância de combinar senhas adequadas com controles contra tentativas repetidas. Também reforça que resultados obtidos em um simulador local não substituem testes específicos em FTP, SMB ou aplicações web reais de laboratório.

## Referências

- [Medusa - documentação](http://www.foofus.net/jmk/medusa/medusa.html)
- [Kali Linux](https://www.kali.org/)
- [DVWA](https://github.com/digininja/DVWA)
- [Nmap](https://nmap.org/book/)
