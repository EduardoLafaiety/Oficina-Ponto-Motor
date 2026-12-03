# Mapas da Oficina Ponto Motor

Estes diagramas descrevem o commit-base. Consulte o [inventário](../00-roadmap/inventario-tecnico.md) para os arquivos e os contratos correspondentes.

## Componentes em execução

```mermaid
flowchart LR
    U["Navegador no host"] -->|"HTTP :8081"| W["web · Nginx :80"]
    W -->|"arquivos estáticos"| U
    W -->|"/api/ · HTTP :8080"| A["api · Tomcat e Spring Boot"]
    A --> C["SecurityConfig e Api"]
    C --> S["Workshop e Registry"]
    S -->|"JDBC :5432"| D["db · PostgreSQL"]
    D --> V[("Volume workshop-data")]
```

## Etapas da ordem

```mermaid
stateDiagram-v2
    [*] --> ABERTA: abrir
    ABERTA --> EM_ORCAMENTO: salvar orçamento
    EM_ORCAMENTO --> EM_ORCAMENTO: editar rascunho
    EM_ORCAMENTO --> AGUARDANDO_APROVACAO: enviar
    AGUARDANDO_APROVACAO --> APROVADA: aprovar
    AGUARDANDO_APROVACAO --> RECUSADA: recusar
    AGUARDANDO_APROVACAO --> EM_ORCAMENTO: substituir
    APROVADA --> EM_ORCAMENTO: substituir
    RECUSADA --> EM_ORCAMENTO: substituir
    EM_EXECUCAO --> EM_ORCAMENTO: substituir preservando consumo
    APROVADA --> EM_EXECUCAO: iniciar
    EM_EXECUCAO --> CONCLUIDA: concluir
    CONCLUIDA --> ENTREGUE: entregar
```

A auto-transição do rascunho representa edição na mesma etapa e atualização da revisão. Histórico de mudança de etapa não recebe um evento para cada edição. Serviços e usos têm registros próprios.

## Modelo relacional

```mermaid
erDiagram
    CUSTOMERS o|--|| ACCOUNTS : vincula
    CUSTOMERS ||--o{ VEHICLES : possui
    VEHICLES ||--o{ ORDERS : recebe
    ORDERS ||--o{ QUOTES : versiona
    QUOTES o|--o| ORDERS : "é vigente"
    QUOTES ||--o{ QUOTE_ITEMS : contém
    PARTS o|--o{ QUOTE_ITEMS : referencia
    ACCOUNTS o|--o{ QUOTES : decide
    ORDERS ||--o{ ORDER_HISTORY : registra
    ACCOUNTS ||--o{ ORDER_HISTORY : atua
    QUOTES ||--o{ SERVICES_PERFORMED : ampara
    ACCOUNTS ||--o{ SERVICES_PERFORMED : executa
    QUOTES ||--o{ PART_USAGE : autoriza
    PARTS ||--o{ PART_USAGE : consome
    ACCOUNTS ||--o{ PART_USAGE : registra
```

A tabela `orders` conserva uma referência composta para sua versão vigente. A ligação é opcional até a criação do primeiro rascunho. Um item de mão de obra usa `part_id` nulo. Uma conta de cliente tem necessariamente um cliente vinculado. A FK por si só admite cliente sem conta, enquanto o cadastro normal cria ambos na mesma transação.

## Da recepção ao envio

```mermaid
sequenceDiagram
    actor U as Atendente
    participant R as React
    participant A as Api
    participant W as Workshop
    participant D as PostgreSQL
    U->>R: Seleciona veículo, km e relato
    R->>A: POST /api/orders com sessão e CSRF
    A->>W: open com dados válidos e ator
    W->>D: Cria ordem pelo veículo e grava histórico
    A-->>R: 201 com ID
    U->>R: Adiciona peça e mão de obra
    R->>A: PUT /api/orders/{id}/draft
    A->>W: saveDraft
    W->>D: Cria ou edita versão e grava itens
    A-->>R: 200 com version
    U->>R: Envia versão revisada
    R->>A: POST /api/orders/{id}/quotes/{version}/send
    W->>D: Confere revisão, marca envio e atualiza a etapa
    A-->>R: 204 e consulta de detalhe subsequente
```

## Aprovação do orçamento

```mermaid
sequenceDiagram
    actor C as Cliente
    participant U as Quotes em React
    participant A as Security e Api
    participant W as Workshop.decide
    participant D as PostgreSQL
    C->>U: Aprovar a versão exibida
    U->>A: POST /api/orders/{id}/quotes/{version}/decision
    Note over U,A: Cookie de sessão, header CSRF e decision=APROVADA
    A->>W: Dados válidos e ator autenticado
    W->>D: Buscar ordem do cliente e bloquear a linha
    alt Versão vigente e aguardando aprovação
        W->>D: Gravar decisão, etapa e histórico
        A-->>U: 204
        U->>A: GET /api/orders/{id}
    else Versão substituída ou etapa incompatível
        A-->>U: 409
    else Ordem de outro cliente ou ausente
        A-->>U: 404
    end
```

Trecho do conteúdo da requisição. IDs são ilustrativos e precisam corresponder a uma ordem acessível do laboratório.

```http
POST /api/orders/1045/quotes/1/decision HTTP/1.1
Content-Type: application/json

{"decision":"APROVADA"}
```

## Consumo de estoque

```mermaid
flowchart TD
    A["Mecânico envia parte e quantidade"] --> B["Api.consume valida papel e entrada"]
    B --> C["Workshop.consume bloqueia a ordem"]
    C --> D{"Em execução e dentro do aprovado restante?"}
    D -->|não| E["409 e nenhuma baixa"]
    D -->|sim| F["UPDATE condicional em parts"]
    F --> G{"Uma linha alterada?"}
    G -->|não| E
    G -->|sim| H["INSERT em part_usage"]
    H --> I["Commit único e 204"]
```

A falha na inserção também desfaz a baixa. O teste de concorrência valida o caso de duas ordens disputando a última unidade. A consulta subsequente exibe o novo uso para a ordem e a leitura do catálogo exibe o saldo.
