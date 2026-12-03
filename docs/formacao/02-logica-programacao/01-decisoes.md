# 2.1 · Transformar regras da oficina em algoritmos

## 1. Introdução

“Só entregue uma ordem depois de concluí-la” parece simples. Escrever a regra exige saber quem pode executar a operação, qual é o estado atual, quais mudanças resultam e como reagir a casos inválidos.

## 2. Objetivos de aprendizado

Você vai decompor uma regra, desenhar seus dados de entrada e saída, usar variáveis e condições, escrever pseudocódigo e validar fronteiras com tabelas de exemplos.

## 3. Pré-requisitos

[Fundamentos da computação](../01-fundamentos-computacao/01-processos.md) e [HTTP](../01-fundamentos-computacao/02-redes-http.md). Os trechos com sintaxe Java e TypeScript introduzem apenas os elementos necessários à lógica.

## 4. Fundamentos teóricos

Um **algoritmo** é uma sequência de passos que transforma entradas em resultados. Antes de escolher a sintaxe, decomponha a necessidade em operações menores. Para entrega, separe identificar o autor, carregar a ordem, decidir se a etapa permite entrega, gravar a etapa e registrar histórico. Assim você consegue testar a decisão sem carregar todo o sistema.

| Conceito | Funcionamento e uso | Trade-off e erro comum |
| --- | --- | --- |
| Variável | Nome associado a um valor durante a execução. Pode carregar uma entrada ou guardar resultado intermediário. | Use nomes que expressem papel e unidade, como `quantidadeUsada`. Reusar a mesma variável para quantidade e saldo impede seguir o cálculo. |
| Constante | Valor preservado no escopo por convenção ou garantia da linguagem, como `final` em Java para uma atribuição. | Use quando o vínculo não precisa mudar. Em uma referência para coleção, vínculo constante e conteúdo imutável têm garantias diferentes. |
| Tipo | Define o conjunto de valores e operações relevantes. Inteiros servem para contagens, booleanos para condições, enums para um conjunto limitado de estados e strings para texto. | Valide entradas externas mesmo usando tipos. Em JavaScript, um campo numérico do formulário pode chegar como texto. |
| Operador | Soma, compara ou combina valores. `&&` exige as duas condições e `\|\|` aceita ao menos uma. | Use parênteses para deixar a intenção clara. Em curto-circuito, a segunda condição pode nem ser avaliada. |
| Condicional | Escolhe um caminho. Uma cláusula de guarda devolve erro ou saída cedo quando uma condição impede continuar. | Útil para verificar pré-condições. Muitos ramos aninhados aumentam o esforço para raciocinar sobre todos os caminhos. |
| Função ou método | Bloco nomeado com entradas, saída e possíveis efeitos. Falhas podem ser explicitadas com retorno ou exceção. | Separe decisões puras de gravações quando isso simplificar o teste. Um nome de método deve indicar seus efeitos relevantes. |
| Pseudocódigo | Texto estruturado para comunicar passos sem depender de uma linguagem. | Use para discutir uma regra com a equipe e derive casos de teste. Implemente e valide a regra no ambiente real para testar suas garantias. |

## 5. Analogias e explicações didáticas

Uma ficha de balcão tem campos com papéis diferentes. Placa é texto, quilometragem é contagem inteira e etapa é uma opção de uma lista. A ficha de entrega tem uma instrução: prossiga apenas se o serviço estiver concluído. O algoritmo explicita o que acontece quando essa instrução falha, inclusive preservar a ordem e informar o motivo.

## 6. Exemplos básicos

Exemplo didático que isola a decisão de etapa:

```text
função destinoDaEntrega(etapaAtual):
    se etapaAtual é diferente de CONCLUIDA:
        retornar erro "etapa incompatível"
    retornar ENTREGUE
```

| Entrada | Retorno |
| --- | --- |
| `ABERTA` | erro |
| `EM_EXECUCAO` | erro |
| `CONCLUIDA` | `ENTREGUE` |
| `ENTREGUE` | erro na segunda tentativa |

O retorno da função pode orientar uma gravação posterior. Na aplicação real, autorização, verificação da etapa e persistência também precisam se manter coerentes quando pedidos chegam em paralelo.

## 7. Aprofundamento técnico

Um **estado** descreve um momento do fluxo. Uma **transição** liga estado atual a próximo estado, com pré-condições. Uma **invariante** é uma regra que deve continuar verdadeira após as operações. “O estoque nunca fica negativo” é invariante. “O mecânico pode iniciar apenas quando a ordem está aprovada” é pré-condição.

Faça um rastreio manual de curto-circuito com `oficinaAberta && mecanicoDisponivel`. Se a primeira condição for falsa, a segunda fica sem avaliação. Use essa propriedade para proteger acessos a dados opcionais e evite esconder gravações no segundo operando. As comparações podem ter particularidades da linguagem. Em Java, `==` compara valores primitivos e identidade de referências. Para texto, compare conteúdo com `equals`. Em `enum`, cada constante é uma instância única e `==` expressa a comparação de identidade esperada.

A lógica do negócio precisa ser reavaliada na fronteira que grava os dados. A interface melhora o feedback ao esconder ações incompatíveis, mas a etapa pode mudar desde que a página foi carregada. A API valida no momento da operação e a transação vincula validação, atualização e histórico.

## 8. Aplicação prática no projeto

Siga a entrega da ordem. A interface usa `OrderDetail.tsx`, função `Execution`, para oferecer a ação a um atendente quando a etapa é `CONCLUIDA`. Ao clicar, `run` envia `POST /api/orders/{id}/actions` com `{"action":"ENTREGAR"}`. O controller verifica o papel, e `Workshop.transition` avalia a etapa corrente. A resposta de sucesso é `204`. A interface consulta o detalhe de novo e passa a exibir `Entregue` e o histórico.

O teste `deliversAnOrderAndKeepsItsApprovedPricesAndHistory` verifica entrega precoce (`409`), tentativa como mecânico (`403`) e sucesso após conclusão (`204`). Veja [backend/src/test/java/br/com/oficina/WorkshopFlowTest.java](../../../backend/src/test/java/br/com/oficina/WorkshopFlowTest.java#L150).

## 9. Análise do código-fonte

Trecho de `backend/src/main/java/br/com/oficina/Workshop.java`, classe `Workshop`, método `transition`. Veja [o método completo](../../../backend/src/main/java/br/com/oficina/Workshop.java#L200).

```java
case ENTREGAR -> {
    requireStage(order, Stage.CONCLUIDA);
    move(id, Stage.ENTREGUE, "Entrega do veículo registrada.", actor);
}
```

O `switch` externo escolhe o ramo pelo enum `Action`. Antes dele, `lock` carrega a ordem com bloqueio de linha. A primeira chamada no ramo é uma guarda. `requireStage` percorre as etapas permitidas e retorna na primeira coincidência. Sem coincidência, lança conflito. A segunda chamada atualiza `orders.stage` e grava autor, horário e texto em `order_history`. Entrada válida é ordem existente, atendente autorizado e etapa concluída. O efeito persistido é a etapa entregue com um evento novo.

A verificação de papel está em `backend/src/main/java/br/com/oficina/Api.java`, classe `Api`, método `transition`. Veja [a anotação e o controller](../../../backend/src/main/java/br/com/oficina/Api.java#L117). As condições examinam ação e papel. Isso separa a pergunta “quem pode pedir isto?” de “a ordem pode avançar agora?”. Implementar um campo genérico do tipo `status` editável reduziria a expressividade do contrato e exigiria reintroduzir as mesmas regras em outro lugar.

## 10. Fluxos e diagramas

```mermaid
flowchart TD
    A["Atendente solicita entrega"] --> B{"Etapa CONCLUIDA?"}
    B -->|sim| C["Atualizar etapa e registrar histórico"]
    B -->|não| D["Responder 409"]
    C --> E["Responder 204 e recarregar detalhe"]
```

O diagrama começa após autenticação e autorização. A linha que decide pelo `409` usa os dados lidos dentro da transação, não o estado antigo mostrado pela interface.

## 11. Boas práticas

Produza a tabela de exemplos antes de programar. Inclua entrada inválida, fronteira, sucesso e repetição. Identifique os pontos em que o algoritmo altera estado. Em depuração, formule “se o ramo X executar, espero ver Y” e inspecione um valor por vez.

## 12. Erros comuns

- Confundir tipo permitido e valor permitido. `APROVADA` é uma etapa válida e não permite entrega.
- Validar apenas no botão.
- Atualizar a ordem antes da guarda e deixar a falha produzir efeitos.
- Confundir conflito de estado com falta de permissão.
- Criar uma regra a partir de um caso feliz e esquecer a repetição.

## 13. Aplicação no mercado de trabalho

Um ticket costuma começar em linguagem de negócio. Uma tabela de decisão ajuda produto, engenharia e qualidade a concordarem sobre o resultado. Se quem solicitou diz “até concluir”, pergunte se a operação vale na etapa concluída ou também após a entrega. Essa diferença vira casos de teste.

## 14. Exercícios de fixação

1. Por que `EM_EXECUCAO` é um valor válido, mas inválido para a ação `ENTREGAR`?
2. Escreva uma tabela cruzando dois perfis e duas etapas para a entrega.
3. Qual valor faz `temEtapaFiltro && etapaDaOrdem === etapaFiltro` parar após o primeiro operando?

## 15. Desafios práticos

| Nível e contexto | Objetivo, requisitos e conhecimentos | Restrições, aceite e validação | Dicas progressivas |
| --- | --- | --- | --- |
| Iniciante • treinar a recepção | Escreva o pseudocódigo de entrega e trace quatro estados. | Use apenas entrada, guarda e retorno. A tabela deve incluir a repetição na ordem entregue. | Comece pelo único estado de sucesso e enumere os demais. |
| Intermediário • validar abertura | Modele uma função de validação para quilometragem e relato. | Use inteiro não negativo e texto significativo de até 2.000 caracteres. Cubra zero, negativo, fração, espaços e limite. | Defina valores próximos do limite. Compare com `NewOrder` em `Models.java`. |
| Avançado • organizar regras | Faça uma tabela de transições para iniciar, concluir e entregar com papéis. | Sem gravar banco em seu exercício. Apresente cenário de sucesso, falta de autorização e etapa incompatível para cada ação. | Primeiro mode­le o papel, depois o estado. Use a tabela como entrada para um teste. |
| Profissional • usuário relata botão de entrega em página antiga | Escreva um teste de aceitação de conflito e proponha feedback. | Simule outro atendente concluindo a entrega antes do clique tardio. O histórico segue com uma entrega e a interface orienta atualizar a ordem. | Compare estado carregado e persistido. Separe resposta `409` de duplicação de eventos. |

## 16. Perguntas de entrevista técnica

- Como distingue pré-condição, invariante e validação de formato?
- O que muda se a mesma lógica rodar apenas no navegador?

## 17. Resumo do conteúdo

Há uma diferença entre a intenção do usuário, a permissão e o estado que admite uma transição. O pseudocódigo e os casos de fronteira tornam cada decisão verificável.

## 18. Checklist de conhecimentos adquiridos

- [ ] Faço uma tabela de entradas, resultados e efeitos.
- [ ] Distingo enum, texto e booleano.
- [ ] Explico o curto-circuito.
- [ ] Localizo o ponto em que a regra de entrega grava estado e histórico.

## 19. Referências para aprofundamento

[Especificação da linguagem Java 21](https://docs.oracle.com/javase/specs/jls/se21/html/index.html) · [Soluções comentadas](../solucoes/02-01-decisoes.md) · [Próximo capítulo](02-colecoes.md).
