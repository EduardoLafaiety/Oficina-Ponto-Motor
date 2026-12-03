# 1.1 · Do arquivo ao processo

## 1. Introdução

Você clica no endereço da oficina e a página aparece. Para isso, alguns programas precisam estar em execução, embora outros só sejam usados para preparar os arquivos. Neste capítulo você vai distinguir o que está guardado em disco, o que está na memória e o que o processador realmente executa.

## 2. Objetivos de aprendizado

Ao final, identifique CPU, RAM, armazenamento, processo e thread em um exemplo. Explique a diferença entre build e execução. Use o terminal para localizar arquivos, verificar ferramentas e observar o estado do ambiente.

## 3. Pré-requisitos

Nenhum. Use PowerShell a partir da raiz do projeto. Você pode ler e praticar os comandos de inspeção ainda com a oficina desligada. Para acompanhar a inicialização real, siga o [README do sistema](../../../README.md).

## 4. Fundamentos teóricos

| Conceito | O que é, como opera e para que serve | Decisão prática e erro comum |
| --- | --- | --- |
| CPU (Central Processing Unit) | Executa instruções. Núcleos permitem executar trabalho simultâneo. A CPU opera sobre dados trazidos para registradores e caches. | Investigue CPU quando uma operação realmente processa muito. Aumentar CPU costuma ajudar pouco se o trabalho aguarda disco ou rede. |
| RAM (Random Access Memory) | Memória volátil de trabalho. Mantém, entre outros dados, estado dos processos, caches e estruturas usadas pelo sistema operacional. | Coloque dados temporários em memória e persista o que precisa sobreviver ao processo. RAM ocupada, por si só, não demonstra vazamento. Compare uso ao longo do tempo. |
| Armazenamento | SSD ou disco mantém arquivos quando o processo encerra. O sistema operacional oferece diretórios, permissões e operações de leitura e gravação. | JAR e dados do banco são arquivos de naturezas diferentes. Recriar uma imagem pode substituir binários, e o volume mantém os dados separados. |
| Sistema operacional | Gerencia memória, arquivos, dispositivos e escalonamento. Programas solicitam recursos por interfaces do sistema. | A aplicação se apoia nessas interfaces quando abre uma porta ou um arquivo. O ambiente de execução precisa ser compatível com os binários e ferramentas. |
| Processo | Uma instância de programa em execução com identificador (PID), recursos e espaço de endereçamento virtual. Dois processos podem usar o mesmo executável. | Separe serviços em processos quando precisar de ciclos de vida independentes. Vários processos aumentam a necessidade de comunicação e coordenação. |
| Thread | Linha de execução dentro de um processo. Threads têm pilhas próprias e compartilham parte da memória do processo. O sistema ou o runtime coordena o escalonamento. | Trabalho concorrente pode continuar enquanto outro espera. Estado compartilhado exige coordenação. Criar mais threads pode aumentar uso de memória e contenção. |
| Terminal e shell | O terminal apresenta texto. O shell, como PowerShell, interpreta comandos e pode iniciar programas externos. | Prefira comandos de inspeção antes dos de alteração. Observe o diretório atual, os parâmetros e o código de saída. |
| Compilação e interpretação | Compilar transforma uma representação em outra. Interpretar executa instruções lendo uma representação durante a execução. Uma mesma plataforma pode combinar as duas técnicas. | Separe erro de compilação de erro de runtime. Um JAR empacotado pode iniciar e ainda falhar ao tentar conectar ao banco. |

## 5. Analogias e explicações didáticas

Imagine uma oficina com uma bancada, um depósito e dois mecânicos. A bancada representa a RAM que eles usam enquanto trabalham. O depósito representa o armazenamento que mantém o material até amanhã. Os mecânicos representam trabalhadores capazes de executar instruções. A agenda de trabalho se parece com o escalonador.

A analogia tem limites. Um núcleo alterna entre tarefas rapidamente, um processo pode conter várias threads e cada processo tem seu próprio espaço de endereçamento. O arquivo gravado em disco tem uma identidade diferente da instância em execução.

## 6. Exemplos básicos

Na raiz do projeto, rode estes comandos, um de cada vez:

```powershell
Get-Location
Test-Path backend/pom.xml
Get-ChildItem -Name
Get-Command java, docker | Select-Object Name
java -version
```

`Test-Path` retorna `True` se o arquivo estiver acessível pelo caminho relativo. O pipe `|` passa a saída do comando anterior ao seguinte. Para cmdlets do PowerShell, os elementos normalmente são objetos. `java -version` consulta o Java do terminal. A versão dentro da imagem pode diferir. Use `$LASTEXITCODE` logo depois de um comando externo para consultar seu código de saída.

Em seguida experimente `Get-Process | Select-Object -First 5 Id, ProcessName`. Os IDs variam entre máquinas e execuções. Processos dentro do Docker Desktop podem estar em outra camada de virtualização e namespace. Para observá-los do ponto de vista deste projeto, compare `docker compose ps` e `docker compose top api` com o ambiente em execução.

## 7. Aprofundamento técnico

Separar **programa**, **processo** e **thread** evita diagnósticos errados. Um programa pode existir em disco sem usar CPU. Ao iniciar o processo, o SO (sistema operacional) prepara memória virtual, abre descritores e escalona threads quando prontas. Uma thread bloqueada aguardando resposta externa pode ceder CPU. Concorrência significa lidar com tarefas sobrepostas no tempo. Paralelismo significa executar trabalho simultâneo.

Em Java, o compilador traduz código `.java` em bytecode. A JVM (Java Virtual Machine) carrega classes e pode interpretar bytecode ou compilar trechos quentes para código nativo com JIT (Just-In-Time). O JDK (Java Development Kit) traz ferramentas de desenvolvimento e o runtime. JRE (Java Runtime Environment) designa o ambiente de execução. JAR (Java Archive) empacota o código e recursos. O plugin Spring Boot reempacota o JAR para execução com `java -jar`.

O frontend tem outro percurso. O TypeScript é verificado e o Vite produz arquivos estáticos de JavaScript e CSS (Cascading Style Sheets). Node.js participa da construção e do servidor de desenvolvimento. No Compose, Nginx entrega os arquivos e o navegador executa o JavaScript. A aplicação backend continua sendo Java.

## 8. Aplicação prática no projeto

| Pergunta | Evidência no projeto |
| --- | --- |
| Qual processo atende a aplicação Java? | `docker compose top api` e a entrada do Dockerfile. A JVM inicia Spring Boot e Tomcat. |
| Quem responde com o arquivo da página? | Nginx no contêiner `web`, configurado em `frontend/nginx.conf`. |
| Onde as ordens sobrevivem a uma reinicialização da API? | PostgreSQL em `db` e o volume `workshop-data`. |
| Onde vive a sessão corrente? | No servidor, com o cookie identificador no navegador. Reiniciar a API pode invalidar a sessão desta instalação. |
| O computador do usuário executa TypeScript diretamente? | O build gera JavaScript servido ao navegador. O arquivo `.tsx` serve de entrada do build. |

## 9. Análise do código-fonte

Trecho de `backend/Dockerfile`, sem classe ou método por ser configuração. Veja o [arquivo completo](../../../backend/Dockerfile).

```dockerfile
FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
```

`FROM` declara a imagem-base. O nome `build` permite referenciar esse estágio mais tarde. `WORKDIR` define o diretório usado pelas instruções seguintes. As instruções intermediárias copiam o Maven Wrapper, resolvem dependências e rodam `./mvnw -B -DskipTests package`. O build aqui empacota. A validação da aplicação ocorre em comando separado com `verify`.

Trecho final do mesmo arquivo:

```dockerfile
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/target/oficina-1.0.0.jar app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

O segundo estágio recebe o artefato em vez de todo o ambiente de build. `USER 10001` executa com usuário numérico e sem o UID de root. `EXPOSE 8080` documenta a porta esperada e não cria um mapeamento no host. `ENTRYPOINT` escolhe o executável e seus argumentos ao iniciar o contêiner.

Trecho de `backend/src/main/java/br/com/oficina/OficinaApplication.java`, classe `OficinaApplication`, método `main`. Veja o [arquivo completo](../../../backend/src/main/java/br/com/oficina/OficinaApplication.java).

```java
public static void main(String[] args) {
    SpringApplication.run(OficinaApplication.class, args);
}
```

`String[] args` recebe os argumentos do programa. `static` permite a chamada a partir da classe, antes da criação de uma instância dessa classe. `SpringApplication.run` usa a classe como fonte de configuração e inicia o contexto e a aplicação web. A saída observável inclui logs de inicialização e o processo disponível para atender requisições. A ausência de conectividade com PostgreSQL pode encerrar a inicialização mesmo com o bytecode válido.

## 10. Fluxos e diagramas

```mermaid
flowchart LR
    A["Arquivos .java e pom.xml"] --> B["Maven compila e empacota"]
    B --> C["JAR em armazenamento"]
    C --> D["java -jar abre o processo"]
    D --> E["JVM carrega classes"]
    E --> F["Spring e Tomcat inicializam a API"]
```

## 11. Boas práticas

Registre qual comando rodou, em qual diretório e qual versão usou. Reproduza o problema em uma etapa menor. Ao investigar parada, diferencie ausência do processo, inicialização em andamento e falha externa. Use saída e logs como evidências antes de reiniciar.

## 12. Erros comuns

- Rodar um comando fora da raiz e concluir que o arquivo sumiu.
- Confundir PID, nome do executável e nome do serviço Docker.
- Assumir que `-DskipTests` prova que a aplicação funciona.
- Confundir processo ativo com serviço apto a receber tráfego.
- Procurar o binário usado dentro do contêiner com `Get-Command` no host.

## 13. Aplicação no mercado de trabalho

Ao receber “a aplicação não inicia”, uma pessoa desenvolvedora precisa localizar a primeira falha observável. A sequência build → processo → inicialização → dependências reduz tentativas no escuro. Em revisão de código, diferencie o ambiente que compila do ambiente que roda e avalie quais dependências cada um precisa.

## 14. Exercícios de fixação

1. Classifique `OficinaApplication.java`, `app.jar`, JVM em execução, uma thread do servidor e o volume do banco.
2. Explique por que reiniciar a API pode alterar a sessão e preservar a ordem.
3. Indique o que muda ao executar `java -version` no host e em `docker compose exec -T api java -version`.

## 15. Desafios práticos

| Nível e contexto | Objetivo, requisitos e conhecimentos | Restrições, aceite e validação | Dicas progressivas |
| --- | --- | --- | --- |
| Iniciante • primeiro acesso à oficina | Localize o manifesto Java e descreva os arquivos da raiz usando caminhos relativos. | Use comandos de leitura. Obtenha `True` para o POM e registre o diretório que torna o resultado possível. | Comece com `Get-Location`. Depois use `Test-Path`. |
| Intermediário • versões divergem entre colegas | Compare o Java do host com o da imagem e explique qual compila o Dockerfile. | Com Compose ativo, anote as duas versões e encontre o alvo 21 no POM. Se as versões coincidirem, explique mesmo assim as origens independentes. | Leia o primeiro `FROM`. Depois inspecione `java -version` dentro de `api`. |
| Avançado • a API subiu e o banco ainda inicializa | Identifique processo, condição de saúde e linha de log que sustenta o diagnóstico. | Faça inspeção sem apagar volume ou encerrar serviços. Entregue duas evidências e diferencie inicialização de prontidão. | Compare `ps` com `logs`. Leia `depends_on` de `api` e de `web`. |
| Profissional • entrega para outro desenvolvedor | Escreva um runbook de diagnóstico de oito linhas para build, processo, porta e logs. | Use comandos reproduzíveis e informe quando parar. Valide pedindo a outra pessoa ou em um novo terminal que derive o próximo passo com as saídas. | Para cada comando, defina um resultado saudável e uma hipótese quando ele falhar. |

## 16. Perguntas de entrevista técnica

- O que threads de um processo compartilham? Que efeito isso pode ter em uma aplicação web?
- Um JAR compilou e a API não iniciou. Quais evidências você recolhe em seguida?

## 17. Resumo do conteúdo

Arquivos são entradas ou artefatos. A execução cria processos e threads. Configuração, rede e dependências influenciam o comportamento depois da compilação.

## 18. Checklist de conhecimentos adquiridos

- [ ] Distingo CPU, RAM e armazenamento em uma investigação.
- [ ] Identifico programa, processo e thread.
- [ ] Consigo explicar por que o build e a execução usam imagens diferentes.
- [ ] Consigo coletar versão, status e log sem alterar o ambiente.

## 19. Referências para aprofundamento

[Especificação da JVM 21](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html) · [Pipelines do PowerShell](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_pipelines) · [Soluções comentadas](../solucoes/01-01-processos.md).
