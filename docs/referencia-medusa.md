# Anotações para continuar o laboratório com Medusa

Esta página não registra uma execução. São apenas lembretes de como o desafio original pode ser continuado em VMs próprias, numa rede isolada e com autorização.

## Conferir a instalação

```bash
medusa -V
medusa -d
medusa -M ftp -q
medusa -M smbnt -q
medusa -M web-form -q
```

A disponibilidade dos módulos depende da versão instalada.

## Descobrir os serviços da VM de laboratório

Depois de identificar o IP privado da VM Metasploitable, conferir somente as portas necessárias:

```bash
nmap -sV -p 21,80,139,445 IP_DA_VM
```

## Exemplos de comandos para o laboratório

FTP, usando uma conta de teste e uma lista pequena:

```bash
medusa -h IP_DA_VM -M ftp -u USUARIO_DE_TESTE -P wordlists/bruteforce_candidates.txt -t 1 -f -O results/medusa-ftp.txt
```

SMB, usando uma senha de teste contra usuários criados para o laboratório:

```bash
medusa -h IP_DA_VM -M smbnt -U wordlists/spraying_users.txt -p 'SENHA_DE_TESTE' -t 1 -O results/medusa-smb.txt
```

## DVWA

O formulário web pode exigir cookies, sessão e token anti-CSRF. Antes de montar um comando com o módulo `web-form`, verificar no navegador a requisição enviada, o método, o caminho, os nomes dos campos e a resposta apresentada quando a senha está errada. A sintaxe varia conforme a tela e a versão.

## Evidências para uma execução futura

- Versão do Kali e do Medusa.
- Configuração Host-Only das VMs e endereços IP privados.
- Resultado da descoberta de portas com Nmap.
- Saída original do Medusa para FTP e SMB.
- Evidência do formulário DVWA, se o teste web for realizado.
- Validação independente de eventual autenticação aceita.
- Observações sobre limites, bloqueios e mitigação.

Não misturar as evidências futuras com `results/`, que contém apenas a execução do simulador HTTP local.
