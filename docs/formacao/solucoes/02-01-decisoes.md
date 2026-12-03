# Soluções • 2.1 Decisões e transições

## Fixação

1. `EM_EXECUCAO` pertence a `Stage`. A ação `ENTREGAR` exige o valor específico `CONCLUIDA`. Tipo e pré-condição expressam restrições de ordens diferentes.
2. Com atendente e `CONCLUIDA` espere `204`. Com atendente e `EM_EXECUCAO` espere `409`. Com mecânico em qualquer das duas, espere `403` para entrega, com sessão e CSRF válidos.
3. Quando `temEtapaFiltro` é falso, o `&&` devolve falso e dispensa o segundo operando.

## Iniciante

```text
entrada etapa
se etapa ≠ CONCLUIDA, devolver conflito
devolver ENTREGUE
```

Use `ABERTA`, `EM_EXECUCAO`, `CONCLUIDA` e `ENTREGUE`. Anote quantas vezes o ramo de alteração é alcançado. A previsão é apenas uma. Separe a função de decisão de uma eventual gravação para testar a tabela sem banco.

## Intermediário

Pseudocódigo didático:

```text
se km não for inteiro ou estiver fora de [0, 2147483647], rejeitar
se relato estiver ausente, tiver mais de 2000 caracteres
ou ficar vazio depois de remover espaços das pontas, rejeitar
aceitar
```

`0` com relato válido passa. `-1` e `1.5` falham. `'   '` falha e texto significativo de 2.000 caracteres passa. O teto de quilometragem decorre do `Integer` da entrada e do `int` do PostgreSQL. `NewOrder` expressa as anotações de validação, e o backend elimina espaços periféricos antes de gravar. No teste de código Unicode, compare a unidade de contagem usada pela plataforma com a definição do requisito.

## Avançado

| Ação | Quem | Etapa necessária | Destino |
| --- | --- | --- | --- |
| INICIAR | Mecânico | APROVADA | EM_EXECUCAO |
| CONCLUIR | Mecânico | EM_EXECUCAO | CONCLUIDA |
| ENTREGAR | Atendente | CONCLUIDA | ENTREGUE |

Derive de cada linha três testes. Com ator e etapa iguais à regra, espere sucesso. Troque o ator com etapa correta para verificar `403`. Troque a etapa com ator correto para verificar `409`. Se modelar isso como função pura, retorne resultados distintos e deixe a camada HTTP mapeá-los.

## Profissional

Dado que duas telas carregaram a mesma ordem concluída, quando a primeira entrega e a segunda envia a ação com a leitura antiga, então a primeira recebe `204`, a segunda recebe `409`, a etapa final é `ENTREGUE` e há um evento de entrega. Verifique o histórico por etapa e pela nota de entrega. Sugestão de feedback para o teste de interface: apresentar o erro retornado e a ação **Atualizar ordem**, já disponível na tela de detalhes. Repetir o comando é outro pedido de mudança, enquanto atualizar o detalhe é uma leitura. [Voltar ao capítulo](../02-logica-programacao/01-decisoes.md).
