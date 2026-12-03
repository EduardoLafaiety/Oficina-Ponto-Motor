# Desafio final • agenda de recepção e portal Angular

**Enunciado de extensão para uma branch de formação.** Uma oficina precisa reservar horário para receber um veículo. O cliente solicita a reserva, a recepção confirma ou recusa e, no check-in, a reserva confirmada pode gerar uma ordem. Projete o recurso preservando titularidade, concorrência e histórico. Construa a interface nova com Angular em projeto separado e reutilize ou estenda o backend Java e Spring Boot de forma incremental.

## Requisitos básicos

- Como cliente, solicito e consulto apenas minhas reservas. Como atendente, confirmo, recuso e faço check-in. Defina o que acontece com cancelamento e atraso.
- Dois agendamentos confirmados não podem ocupar o mesmo box no mesmo intervalo. Defina se limites são inclusivos ou exclusivos, unidade de tempo e fuso. Teste pedidos concorrentes.
- O check-in de uma reserva confirmada gera no máximo uma ordem. Defina a resposta para nova tentativa e como a API recupera o resultado da primeira.
- A interface Angular deve mostrar carregamento, lista vazia, falha e conflito. Navegação por teclado, rótulos e retorno de foco fazem parte do aceite.
- A API REST deve validar dados e permissão do lado servidor. Documente contrato, autenticação, titularidade, status de erro e exemplos sem segredos.
- Introduza as tabelas com nova migração Flyway. Mostre como a versão roda com dados antigos e como recuperar uma cópia em caso de falha.
- Cubra decisão de domínio, persistência, autorização, disputa de horário e interação de ponta a ponta. Explique o papel de cada nível de teste.

## Entregáveis

1. Requisitos com critérios verificáveis, atores, cenários de erro e questões que precisaram de decisão.
2. Modelo de domínio com estados, tempo e restrições. Diagrama de sequência do check-in e duas decisões arquiteturais com trade-offs.
3. Backend Java 21 e Spring Boot com contrato HTTP, PostgreSQL, migração, validação, testes e instruções de execução.
4. Cliente Angular com componentes, formulários, roteamento e consumo da API. Justifique as escolhas de estado, sessão e integração.
5. Docker e Compose para laboratório. Pipeline de CI/CD (integração e entrega contínuas) de treino com testes, build e um artefato identificado por commit.
6. Implantação de homologação e smoke test. Se não houver conta de nuvem, execute a homologação em ambiente isolado local e documente a adaptação para serviço gerenciado. Demonstre rollback sem dados reais.
7. Observabilidade com health checks, logs estruturados com correlação e ao menos uma métrica de falha ou latência. Inclua um incidente simulado com causa e recuperação.
8. README com configuração, decisão de segurança, diagrama de componentes, roteiro de demonstração e instruções de operação reproduzíveis.

## Marcos

| Marco | Demonstração |
| --- | --- |
| Refinamento | Tabela de regras e cenário ambíguo decidido com justificativa. |
| Primeira fatia vertical | Solicitação de reserva no Angular chega ao banco e reaparece ao recarregar. |
| Regras e segurança | Conflitos reproduzidos, titularidade verificada e nenhum check-in duplicado. |
| Operação | Pipeline executado, homologação acessível e incidente diagnosticado. |
| Revisão | Outra pessoa executa o README e você explica uma alternativa para cada decisão principal. |

## Rubrica

| Dimensão | Pontos |
| --- | ---: |
| Requisitos claros, domínio e critérios de aceitação | 15 |
| Backend, contrato HTTP e persistência | 20 |
| Localização de conflitos, concorrência e segurança | 20 |
| Interface Angular funcional e acessível | 15 |
| Testes automatizados e capacidade de explicar suas evidências | 15 |
| Docker, pipeline, implantação, observabilidade e documentação | 15 |

Aprovação sugerida com **80/100** e quatro verificações obrigatórias. Uma execução independente recria o ambiente. Um cliente não acessa reserva de outro. A disputa pelo mesmo intervalo permite uma confirmação. Repetir check-in não cria nova ordem. Se alguma verificação falhar, corrija e reapresente a evidência antes de avançar.

[Voltar ao roadmap](../00-roadmap/README.md).
