# Roadmap e avaliação

As horas incluem leitura, prática, depuração e revisão. São estimativas, ajustáveis conforme as evidências que você produz. Reserve sessões de 60 a 90 minutos. Em cada sessão, formule uma previsão, execute um experimento e registre resultado, causa e próximo passo.

## Mapa progressivo

| Ordem | Módulo | Pré-requisitos | Horas | Evidência para avançar |
| --- | --- | --- | ---: | --- |
| 01 | [Computação](../01-fundamentos-computacao/01-processos.md) | Nenhum | 8–12 | Identifica processo, arquivo, porta e origem de uma falha HTTP |
| 02 | [Lógica](../02-logica-programacao/01-decisoes.md) | 01 | 10–16 | Escreve regra e casos de fronteira sem consultar a solução |
| 03 | Java 21 | 02 | 20–30 | Compila e testa uma regra com records, enum e BigDecimal |
| 04 | Orientação a objetos | 03 | 12–18 | Modela responsabilidades e justifica a composição |
| 05 | Domínio | 02–04 | 12–18 | Explica cada transição e demonstra invariantes com testes |
| 06 | Arquitetura | 04–05 | 10–16 | Desenha dependências e sustenta uma decisão arquitetural |
| 07 | Spring Boot | 03–06 | 18–28 | Implementa uma operação validada e explica seu ciclo de execução |
| 08 | Banco de dados | 02, 05 e 07 | 18–28 | Modela uma tabela, interpreta JOIN e explica a atomicidade |
| 09 | APIs REST | 01 e 05–08 | 12–20 | Especifica e testa respostas de sucesso e erro |
| 10 | Frontend real e Angular | 02 e 09 | 24–38 | Rastreia uma tela React e reproduz um fluxo em Angular |
| 11 | Segurança | 07–10 | 12–20 | Demonstra isolamento entre clientes e explica sessão e CSRF |
| 12 | Qualidade e testes | 05 e 07–11 | 14–22 | Escreve regressão, decide nível de teste e revisa o diff |
| 13 | Git e equipe | 01 e 12 | 8–14 | Resolve conflito numa branch e apresenta um PR revisável |
| 14 | Infraestrutura | 01, 07–09 | 10–16 | Reconstrói o ambiente e diagnostica rota, volume e readiness |
| 15 | Cloud e DevOps | 11–14 | 12–20 | Apresenta pipeline, implantação e rollback reproduzíveis |
| 16 | Observabilidade | 08–09 e 14–15 | 12–20 | Mostra hipótese, evidência e correção de uma falha controlada |
| 17 | Engenharia e carreira | 05, 12–13 e 16 | 10–16 | Refina um ticket, revisa uma mudança e apresenta decisões |
| 18 | [Desafio final](../18-desafios-integradores/desafio-final.md) | 01–17 | 30–50 | Entrega vertical, demonstra operação e defende as decisões |

Git básico pode ser praticado desde a primeira sessão com `git status`, `git diff` e branches de estudo. A sequência acima posiciona o trabalho colaborativo completo depois das primeiras mudanças testadas.

## Matriz de competências

Use a escala **0** para reconhecer o termo, **1** para resolver com orientação, **2** para resolver e explicar sem roteiro, e **3** para resolver uma variação e justificar alternativas com evidências.

| Competência | Objetivo e evidência |
| --- | --- |
| Ambiente e rede | Nível 2 após 01. Identifique a camada que respondeu e prove com porta, status e log. |
| Algoritmos e dados | Nível 2 após 02 e nível 3 após 08. Faça rastreio manual, implemente e meça uma variante. |
| Java, projeto e domínio | Nível 2 após 05. Construa modelo, regra, testes positivos e negativos. |
| Backend e contrato HTTP | Nível 2 após 09. Entregue validação, resposta de erro e persistência observável. |
| Frontend e acessibilidade | Nível 2 após 10. Demonstre foco, teclado, estados de erro e reconsulta de dados. |
| Segurança e qualidade | Nível 3 após 12. Demonstre autorização da operação e do recurso sob cenários distintos. |
| Operação e diagnóstico | Nível 2 após 16. Reproduza incidente, formule hipóteses e compare a recuperação. |
| Colaboração e comunicação | Nível 2 após 17. Apresente um PR pequeno, aceite revisões e registre consequências. |

## Avaliações periódicas

- [ ] **Marco A • 01–02.** Sem roteiro, desenhe a comunicação navegador–API–banco, explique `401`, derive o filtro do painel e calcule R$ 339,90. Valide com pelo menos dois casos de fronteira. Exija nível 2 nas duas primeiras competências.
- [ ] **Marco B • 03–06.** Proponha a regra de revisão de orçamento, desenhe os estados e descreva como impedir uso após substituição. Exija um cenário de sucesso, um de erro e uma justificativa de arquitetura.
- [ ] **Marco C • 07–12.** Entregue uma pequena funcionalidade com API, persistência, tela, controle de acesso e teste HTTP. O contrato deve ser executável e a mudança de banco reproduzível.
- [ ] **Marco D • 13–17.** Prepare um PR de treino, reconstrua o ambiente, diagnostique falha simulada e defenda um procedimento de rollback com dados de teste.
- [ ] **Marco E • 18.** Execute o desafio integrador, repita uma etapa sem as suas notas e alcance a [rubrica mínima](../18-desafios-integradores/desafio-final.md#rubrica).

Registre por sessão **data, tarefa, previsão, evidência, explicação de memória e dúvida em aberto**. Se decorou a solução, troque uma condição de entrada e explique qual linha ou camada precisa reagir e por quê.
