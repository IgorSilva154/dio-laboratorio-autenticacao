# Por que adaptei o desafio

Durante a preparação do projeto, percebi que meu computador não tem recursos suficientes para manter uma máquina virtual com Kali Linux em funcionamento e executar os testes com o Medusa. Como não conseguiria montar esse ambiente de forma adequada, procurei uma alternativa para praticar os conceitos estudados.

Fiz essa adaptação com apoio de inteligência artificial. A ferramenta me ajudou a planejar a estrutura do laboratório, desenvolver o simulador HTTP em Python, organizar os cenários de teste e revisar a documentação. Também utilizei o código para executar as tentativas localmente e registrar as respostas recebidas.

A proposta foi reproduzir, de forma didática, a lógica dos testes apresentados no desafio:

- testar uma lista pequena de senhas contra uma conta fictícia, representando brute force;
- testar a mesma senha fictícia em várias contas, representando password spraying;
- observar o bloqueio de uma conta depois de tentativas incorretas consecutivas.

O simulador é executado diretamente no computador, sem máquina virtual e sem bibliotecas externas. O serviço de teste fica restrito ao endereço local `127.0.0.1`. As contas e senhas são fictícias e foram criadas somente para essa demonstração.

## O que esta adaptação demonstra

A simulação permite observar a lógica das tentativas repetidas de autenticação, a diferença entre brute force e password spraying e o efeito de uma regra de bloqueio após falhas consecutivas. O próprio script envia as requisições ao serviço local, recebe os códigos de resposta HTTP e registra os resultados em CSV, JSON e TXT.

## Limitações

A simulação reproduz os conceitos e o fluxo lógico dos cenários, mas não equivale tecnicamente à execução do desafio original com Kali Linux e Medusa. Não foram realizados testes em FTP, SMB, DVWA ou Metasploitable 2. Portanto, os resultados publicados correspondem somente ao simulador HTTP local em Python.

Também não foi incluída captura de tela de uma execução no Kali, pois esse ambiente não foi montado. Para não criar uma evidência que não corresponde ao que foi feito, mantive os registros da simulação em formato de relatório, CSV e JSON.

Se houver disponibilidade de um computador com recursos para executar as máquinas virtuais, o laboratório poderá ser complementado posteriormente com os testes específicos de FTP, SMB e DVWA.
