# Inventário técnico da Oficina Ponto Motor

Referência do laboratório • commit `f104749`, branch `main`. Os caminhos abaixo são completos a partir da raiz do projeto. As justificativas de arquitetura são inferências a partir do código e da configuração. O repositório tem o [README de execução](../../../README.md) como histórico de decisões disponível nesta base.

## O problema e os atores

Uma oficina recebe um veículo, negocia o orçamento, registra o trabalho e entrega o veículo. O cliente precisa saber qual proposta pode decidir e consultar o histórico depois. A oficina precisa impedir consumo acima do saldo físico e da quantidade aprovada.

- **Atendente:** cadastra cliente e veículo, abre ordem, gerencia catálogo e reposição, cria e envia orçamento e entrega a ordem concluída.
- **Mecânico:** consulta ordens e estoque, inicia a execução após aprovação, registra serviço e consumo e conclui a ordem.
- **Cliente:** acompanha as próprias ordens, consulta versões enviadas e decide sobre a versão vigente em espera.

## Árvore comentada

```text
/
├── README.md, .env.example, .gitignore   execução, configuração de exemplo e exclusões
├── compose.yaml                          topologia local, volume e portas
├── backend/
│   ├── pom.xml, mvnw, mvnw.cmd, .mvn/     dependências, build e Maven Wrapper
│   ├── Dockerfile, .dockerignore         imagem em duas etapas e exclusões do contexto
│   └── src/
│       ├── main/java/br/com/oficina/      inicialização, HTTP, domínio, dados, segurança
│       ├── main/resources/
│       │   ├── application.yaml           configuração Spring e cookie
│       │   └── db/migration/V1__workshop.sql
│       └── test/java/br/com/oficina/WorkshopFlowTest.java
└── frontend/
    ├── package.json, package-lock.json    scripts, dependências diretas e árvore resolvida
    ├── tsconfig.json, vite.config.ts      regras TypeScript e proxy em desenvolvimento
    ├── index.html                         idioma pt-BR e ponto de montagem
    ├── Dockerfile, .dockerignore, nginx.conf
    └── src/                               componentes, tipos, cliente HTTP e estilos
```

### Backend

| Arquivo | Responsabilidade |
| --- | --- |
| [OficinaApplication.java](../../../backend/src/main/java/br/com/oficina/OficinaApplication.java) | `main` inicia o Spring Boot. |
| [Api.java](../../../backend/src/main/java/br/com/oficina/Api.java) | Controller HTTP. Lê parâmetros e corpos, valida, aplica autorização por função e chama as operações. `me` resolve o ator pelo principal autenticado. |
| [Workshop.java](../../../backend/src/main/java/br/com/oficina/Workshop.java) | Casos de uso da ordem, regras de transição, orçamento, histórico, totalização e consumo. Também executa o SQL da ordem. |
| [Registry.java](../../../backend/src/main/java/br/com/oficina/Registry.java) | Cadastros, catálogo, reposição e consultas de conta. Usa SQL parametrizado. |
| [Models.java](../../../backend/src/main/java/br/com/oficina/Models.java) | Records e enums para entradas, saídas e projeções de consultas. Aplica restrições de validação e formatação monetária. |
| [SecurityConfig.java](../../../backend/src/main/java/br/com/oficina/SecurityConfig.java) | Filtros Spring Security, login, logout, senha BCrypt, autenticação por sessão e respostas de segurança. |
| [ApiProblem.java](../../../backend/src/main/java/br/com/oficina/ApiProblem.java) | Converte falhas de validação, tipos e duplicidade em respostas estruturadas. Centraliza exceções de recurso ausente, entrada inválida e conflito. |
| [DemoData.java](../../../backend/src/main/java/br/com/oficina/DemoData.java) | Carrega cenários fictícios no perfil `dev`. A presença do cliente principal serve de marca de execução. |
| [InitialAccounts.java](../../../backend/src/main/java/br/com/oficina/InitialAccounts.java) | Cria as contas iniciais de atendente e mecânico quando as variáveis estão preenchidas. |
| [application.yaml](../../../backend/src/main/resources/application.yaml) | Porta padrão 8080, data source, Problem Details e sessão de 30 minutos com cookie HttpOnly, SameSite Lax e Secure configurável. |

Java 21 é o alvo de compilação, Maven Wrapper 3.3.4 baixa Maven 3.9.14 e o [POM](../../../backend/pom.xml) fixa Spring Boot 4.0.10. Os starters cobrem Web MVC (Model–View–Controller), JDBC (Java Database Connectivity), validação, segurança, Flyway e testes. A API embute Tomcat. O driver JDBC fala com PostgreSQL 17 por meio do pool de conexões HikariCP. `JdbcClient` associa parâmetros ao SQL e converte colunas para records. AOP (programação orientada a aspectos) dá suporte, via proxies do Spring, à autorização por método e às fronteiras transacionais.

### Frontend

| Arquivo | Responsabilidade |
| --- | --- |
| [main.tsx](../../../frontend/src/main.tsx) e [index.html](../../../frontend/index.html) | Montagem de `App` no nó raiz da página e carregamento do CSS. |
| [App.tsx](../../../frontend/src/App.tsx) | Sessão, login, logout, navegação por fragmento da URL e composição de telas por perfil. |
| [Dashboard.tsx](../../../frontend/src/Dashboard.tsx) | Resumo, busca em memória, filtro e tabela das ordens visíveis. |
| [NewOrder.tsx](../../../frontend/src/NewOrder.tsx) | Cadastro de cliente e veículo, seleção e abertura da ordem. |
| [OrderDetail.tsx](../../../frontend/src/OrderDetail.tsx) | Recepção, histórico, versões, decisão do cliente, execução e entrega. |
| [QuoteEditor.tsx](../../../frontend/src/QuoteEditor.tsx) | Linhas de peça e mão de obra, valores, revisão esperada e envio do rascunho para a API. |
| [Parts.tsx](../../../frontend/src/Parts.tsx) | Catálogo, busca, cadastro e reposição. |
| [api.ts](../../../frontend/src/api.ts) | `fetch`, token CSRF, erros HTTP, cancelamento de consultas e feedback de mutações. |
| [components.tsx](../../../frontend/src/components.tsx) | Componentes comuns de formulário, títulos, carregamento, retorno e estados vazios. |
| [types.ts](../../../frontend/src/types.ts) e [styles.css](../../../frontend/src/styles.css) | Tipos do contrato, formatação pt-BR, layout responsivo e estilos de foco. |

O [manifesto npm](../../../frontend/package.json) fixa React e React DOM 19.3.1, TypeScript 5.9.3, Vite 7.3.8 e Lucide React 0.577.0 para ícones. O build executa `tsc --noEmit` antes de empacotar com Vite. O arquivo [tsconfig.json](../../../frontend/tsconfig.json) ativa modo estrito. Os estados vivem em hooks como `useState` e nos hooks locais `useQuery` e `useAction`. O frontend de laboratório do curso é React. O módulo de Angular fará a comparação e usará um cliente separado para a mesma espécie de contrato. [Documentação oficial do Angular](https://angular.dev/overview).

## Arquitetura e infraestrutura

O backend é um monólito com um processo implantável. Há uma separação pragmática entre controller, serviços e persistência, com SQL junto aos serviços. A interface é uma SPA (Single-Page Application) separada no build e servida na mesma origem da API via proxy reverso. A implantação local tem três serviços, o que permite estudar fronteiras de rede sem pagar a complexidade de dividir o backend em microsserviços. Consulte o [diagrama de componentes](../diagramas/README.md#componentes-em-execução).

- **Desenvolvimento com Compose.** Navegador usa `127.0.0.1:8081`. Nginx serve arquivos em `:80` e encaminha `/api/` para `api:8080`. A API fala com `db:5432`. PostgreSQL é publicado no host em `127.0.0.1:15432` e persiste no volume `workshop-data`.
- **Desenvolvimento fora dos contêineres.** Vite normalmente ouve na porta 5173 e encaminha `/api` para `localhost:8080`. O Spring usa a porta 15432 para o PostgreSQL local por padrão.
- **Build.** O [Dockerfile do backend](../../../backend/Dockerfile) compila em JDK 21 e roda o JAR em JRE 21 como UID 10001. O [Dockerfile web](../../../frontend/Dockerfile) usa Node 24 para o build e copia `dist` para Nginx. Os arquivos `.dockerignore` excluem artefatos locais e configuração de ambiente do contexto.
- **Prontidão.** `pg_isready` é o health check declarado no Compose. A API espera o banco saudável. A dependência do web em relação à API é de inicialização. Se a API ainda estiver iniciando, o proxy pode falhar temporariamente.
- **Entrega.** O commit-base contém execução local via Compose, testes Maven e scripts de build. Na árvore Git desse commit não há workflow de GitHub Actions, configuração Kubernetes, Terraform ou configuração de deploy em nuvem.
- **Integrações.** Em runtime o sistema integra o navegador, Nginx, a API e PostgreSQL. Não há integração externa de pagamento, envio de mensagens ou identidade. Descrições de OpenAPI, Spring Data JPA, Actuator e serviços gerenciados entrarão nos módulos como assuntos de estudo.

## Banco e invariantes

A [migração V1](../../../backend/src/main/resources/db/migration/V1__workshop.sql) cria dez tabelas. **PK** significa primary key (chave primária). **FK** significa foreign key (chave estrangeira). A relação completa está no [diagrama de dados](../diagramas/README.md#modelo-relacional).

| Tabela | Identidade e papel |
| --- | --- |
| `customers` | PK `id`, contato do cliente. |
| `accounts` | PK `id`, e-mail único, hash, papel, FK cliente única e obrigatória para perfil CLIENTE. |
| `vehicles` | PK `id`, FK cliente, placa única e ano limitado. |
| `parts` | PK `id`, SKU (código de catálogo) único, preço decimal e saldo não negativo. |
| `orders` | PK `id`, FK veículo, etapa, quilometragem e FK composta para orçamento vigente quando preenchida. |
| `quotes` | PK composta `(order_id, version)`, revisão do rascunho, envio, decisão, horário e conta decisora. |
| `quote_items` | FK orçamento e FK opcional peça. Descrição, quantidade e preço guardados por versão. Índice único parcial para uma linha por peça e versão. |
| `order_history` | FK ordem e autor. Guarda etapa, texto e horário. |
| `services_performed` | FK orçamento e autor. Guarda descrição e horário da execução. |
| `part_usage` | FK orçamento, peça e autor. Guarda quantidade positiva e horário. |

Em detalhes, a API abre uma transação de leitura `REPEATABLE_READ`, o que mantém um snapshot coerente entre consultas. Em comandos, `FOR UPDATE OF o` serializa alterações à mesma ordem. Para estoque comum a várias ordens, um `UPDATE` condicional limita a baixa e o lançamento de uso ocorre na mesma transação. A validação do saldo contratado soma o uso por ordem e peça, abrangendo versões anteriores. [Isolamento de transações no PostgreSQL 17](https://www.postgresql.org/docs/17/transaction-iso.html).

## Regras rastreáveis

| Necessidade → invariante | Implementação | Evidência |
| --- | --- | --- |
| Abrir uma ordem para um veículo existente e registrar a recepção. | `Api.open` → `Workshop.open`, `INSERT ... SELECT` e `history` na mesma transação. | A suíte abre ordens para seus cenários e o teste de entrega verifica o histórico. |
| Cada cliente só visualiza e decide ordens próprias. | `Workshop.orders`, `detail/checkOwner` e `decide/lock` derivam o cliente pelo veículo. Os papéis são avaliados em `Api`. | `customerCanOnlySeeAndDecideOwnOrders` verifica lista, leitura direta, tentativa de decisão e papéis. |
| Envio congela a versão e a torna decidível. | `saveDraft` compara versão esperada e intenção de substituição. Edição de rascunho e `send` conferem revisão. `decide` confere versão e etapa. | `replacedVersionCannotBeApprovedAndDraftStaysPrivate` e `staleDraftEditsCannotPublishOldItemsOrReplaceASentVersionImplicitly`. |
| Revisão preserva a decisão e os preços antigos e exige nova decisão. | `saveDraft` cria outra versão e muda a etapa para `EM_ORCAMENTO`. `toQuote` lê os preços da versão e marca a vigente. | `revisingAnApprovedQuoteKeepsTheSnapshotAndRequiresNewConsent`. |
| Só consome em execução, dentro do aprovado e do estoque. | `Workshop.consume` verifica etapa, total usado, `UPDATE` condicional e `INSERT` transacional. | `insufficientStockAndOverBudgetLeaveStockAndUsageIntact` e `concurrentOrdersCannotConsumeTheSameLastUnit`. |
| Entrega só após conclusão, com histórico. | `Workshop.transition` exige `CONCLUIDA` para `ENTREGAR` e `move` grava a etapa e o autor. | `deliversAnOrderAndKeepsItsApprovedPricesAndHistory`. |

A aprovação anterior continua consultável como registro histórico. Ao substituir a versão, a validade operacional muda imediatamente porque a ordem passa para orçamento e a versão deixa de ser vigente. A aplicação também aceita revisão em execução, desde que as novas quantidades cubram as peças já utilizadas. O diagrama de [estados e revisão](../diagramas/README.md#etapas-da-ordem) detalha o fluxo.

## Contrato HTTP observado

Todos os caminhos abaixo começam por `/api`. Papéis **A** (atendente), **M** (mecânico) e **C** (cliente). As requisições de escrita exigem o token **CSRF** (Cross-Site Request Forgery) da sessão, inclusive login e logout. O login recebe formulário URL-encoded, ao passo que os comandos com corpo tipado usam **JSON** (JavaScript Object Notation).

| Método e caminho | Quem | Sucesso |
| --- | --- | --- |
| GET `/csrf` | Qualquer | 200, nome do header e token |
| POST `/login` | Qualquer, com CSRF | 204 para credenciais válidas |
| POST `/logout` | Sessão, com CSRF | 204, encerramento da sessão |
| GET `/me` | A/M/C | 200, ator |
| GET `/orders?stage=ABERTA` | A/M/C | 200, lista ordenada por ID decrescente, filtro opcional |
| GET `/orders/{id}` | A/M/C | 200, ordem, orçamentos, histórico, serviços e uso |
| POST `/orders` | A | 201, ID criado |
| GET e POST `/customers` | A | 200 para lista, 201 para cadastro |
| GET `/customers/{id}/vehicles` | A | 200, veículos do cliente |
| POST `/vehicles` | A | 201, veículo criado |
| GET `/parts` | A/M | 200, catálogo |
| POST `/parts` | A | 201, peça criada |
| POST `/parts/{id}/restock` | A | 200, peça com saldo atualizado |
| PUT `/orders/{id}/draft` | A | 200, número da versão |
| POST `/orders/{id}/quotes/{version}/send` | A | 204 |
| POST `/orders/{id}/quotes/{version}/decision` | C titular | 204 |
| POST `/orders/{id}/actions` | M para iniciar/concluir, A para entregar | 204 |
| POST `/orders/{id}/services` e `/usage` | M | 204 |

`401` indica ausência de autenticação para leitura protegida ou credencial inválida no login. `403` pode indicar papel incompatível ou falha CSRF. `404` cobre ausência ou ordem de outro cliente. `409` representa conflito, como versão substituída ou saldo insuficiente. `400` representa entrada inválida. `204` tem corpo vazio. Valores monetários das respostas são strings decimais.

## Qualidade e lacunas para estudo

A [suíte WorkshopFlowTest](../../../backend/src/test/java/br/com/oficina/WorkshopFlowTest.java) usa JUnit, AssertJ, servidor Spring em porta aleatória, cliente HTTP Java com cookies e PostgreSQL real com esquema temporário. O banco de teste é provisionado externamente. A verificação anterior teve sete testes aprovados em Java 21, com um fluxo manual no navegador. No levantamento desta etapa, a validação dos exercícios e a leitura do commit são tratadas separadamente.

| Observação do código | Questão para evolução |
| --- | --- |
| A consulta de detalhes busca os itens dentro de `toQuote` para cada versão. | Medir o padrão 1+N quando o histórico crescer. Avaliar uma consulta em lote sem perder ordenação e legibilidade. |
| O painel filtra a lista recebida. A API suporta etapa, com lista integral dentro do escopo. | Medir volume e latência antes de propor paginação, busca no servidor e índices novos. |
| A API registra consumo, reposição e serviço como operações com efeito. | Avaliar chave de idempotência e reconciliação antes de automatizar retries de escrita. |
| O deploy local usa sessão e banco únicos. | Projetar armazenamento de sessão e backups conforme a necessidade real de escalar e recuperar. |
| Há respostas de erro e logs da aplicação, com health check do banco. | Definir indicadores e uma checagem de prontidão da API antes de conduzir mudanças de produção. |

A separação atende à escala do laboratório e permite seguir um caso de uso sem atravessar várias abstrações. Se testes ou mudanças revelarem forte acoplamento entre SQL e domínio, compare extrair persistência com mudanças menores. Registre a evidência, o custo de migração e a alternativa considerada.
