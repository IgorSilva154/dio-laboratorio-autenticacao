# O que os testes mostraram

Os três testes deste repositório foram executados contra o simulador HTTP local. As contas e senhas são inventadas e ficam somente no script.

## 1. Teste com uma lista de senhas

A lista usada está em `wordlists/bruteforce_candidates.txt`. O script tentou as senhas contra a conta fictícia `ana` e recebeu três respostas de credenciais inválidas antes de encontrar a senha cadastrada na quarta tentativa.

**Resultado registrado:** HTTP `401`, `401`, `401` e `200`.

Isso ilustra por que senhas previsíveis e a ausência de controles de tentativa aumentam o risco de uma conta ser descoberta.

## 2. Password spraying

Foi usada uma única senha de laboratório (`wordlists/spraying_candidate.txt`) contra quatro contas fictícias (`wordlists/spraying_users.txt`). Uma das contas aceitou a senha.

**Resultado registrado:** 4 contas verificadas e 1 autenticação aceita.

A diferença principal é que o spraying distribui uma tentativa entre várias contas, em vez de concentrar muitas senhas em um único usuário.

## 3. Bloqueio após falhas

Neste cenário, o simulador bloqueia uma conta depois de três erros consecutivos.

**Resultado registrado:** HTTP `401`, `401`, `423`, `423`.

A terceira tentativa ativou o bloqueio e a quarta também foi recusada. O `423` é uma escolha do simulador para representar essa condição, não uma regra de resposta de todos os sistemas.

## Recomendações

- Senhas longas e únicas, com bloqueio de senhas comuns/comprometidas.
- MFA em contas importantes.
- Limite de tentativas, espera progressiva e monitoramento.
- Alertas para tentativas em várias contas em um curto intervalo.
- Mensagens de erro que não revelem se determinado usuário existe.
- Restringir FTP e SMB por firewall e segmentação de rede.

O bloqueio precisa ser equilibrado: se for simples demais provocar bloqueio, um atacante pode usar esse controle para atrapalhar o acesso de usuários legítimos.

## Limite dos resultados

Os resultados acima são do simulador HTTP local (`127.0.0.1`). Não foram testados FTP, SMB, DVWA, Kali Linux, Medusa ou Metasploitable 2.
