# 2.2 · Coleções, subtotais e custo dos algoritmos

## 1. Introdução

O painel filtra várias ordens e cada orçamento tem várias linhas. O código precisa transformar, selecionar e somar dados sem perder precisão. Você vai aplicar as mesmas ideias a essas duas partes do sistema.

## 2. Objetivos de aprendizado

Escolha entre lista, mapa e conjunto. Trace uma repetição e diferencie filtro, transformação, teste de existência e redução. Explique Big O com hipóteses explícitas e calcule valores monetários com representação decimal.

## 3. Pré-requisitos

[Decisões, tipos e algoritmos](01-decisoes.md). Para experimentar Java, use Java 21 ou a imagem de build da oficina. Para exemplos de navegador, use o console local com dados fictícios.

## 4. Fundamentos teóricos

| Estrutura ou operação | Como funciona e para que serve | Alternativa e armadilha |
| --- | --- | --- |
| Array | Sequência indexada. Um array Java tem comprimento fixo. Em JavaScript, objetos `Array` oferecem tamanho dinâmico e métodos de transformação. | Use a representação da linguagem que combina com o tamanho e os acessos esperados. Comece a contagem de índices em zero. |
| Lista | Mantém uma sequência de elementos. `ArrayList` usa um array redimensionável e acrescenta ao fim em tempo amortizado constante. | Escolha quando ordem e repetições importam. Uma busca por atributo normalmente percorre os elementos. |
| Mapa | Associa chave a valor. `HashMap` usa hash e igualdade para localizar a chave, com acesso esperado perto de constante quando as chaves se distribuem bem. | Use para agrupar por ID da peça. Se só importa presença, um conjunto é mais expressivo. |
| Conjunto | Representa associação sem duplicatas. Um conjunto por hash testa rapidamente a presença esperada. | Evite para ordenar itens ou guardar quantidades por peça. |
| `filter`, `map`, `some`, redução | Filtro seleciona, mapa de transformação produz outro elemento para cada entrada, `some` para no primeiro verdadeiro e redução acumula um único resultado. | Expressões curtas ajudam na leitura. Um laço explícito facilita inspecionar muitos passos e acumular múltiplos resultados. |
| Complexidade Big O | Limite de crescimento conforme o tamanho da entrada, útil para raciocinar antes de medir. Tempo e memória são medidas separadas. | Um `O(n)` pode ser mais lento para entradas pequenas do que outro algoritmo com custo fixo menor. Banco, rede e alocação pedem medições reais. |

## 5. Analogias e explicações didáticas

Uma lista de ordens é uma pilha de fichas em sequência. Um mapa de uso de peças funciona como uma gaveta por código, com a quantidade acumulada em cada gaveta. Um conjunto de códigos é apenas a relação de gavetas existentes. Escolha a estrutura pela pergunta mais frequente.

## 6. Exemplos básicos

Este trecho didático usa inteiros em centavos para mostrar a ideia de acumulação. Os registros e os valores são exemplos, e a versão real usa `BigDecimal`.

```javascript
const itens = [
  { tipo: 'peca', qtd: 1, precoEmCentavos: 18990 },
  { tipo: 'maoDeObra', qtd: 1, precoEmCentavos: 15000 },
]
let pecas = 0
let maoDeObra = 0
for (const item of itens) {
  const subtotal = item.qtd * item.precoEmCentavos
  if (item.tipo === 'peca') pecas += subtotal
  else maoDeObra += subtotal
}
console.log(pecas, maoDeObra, pecas + maoDeObra)
```

A primeira passagem cria subtotal 18.990 e altera `pecas`. A segunda cria subtotal 15.000 e altera `maoDeObra`. O total é 33.990 centavos. A abordagem em centavos funciona aqui porque só há valores inteiros nessa menor unidade e a soma cabe no intervalo inteiro seguro do JavaScript. Cálculos de juros, taxas ou valores muito grandes pedem política explícita de precisão e arredondamento.

## 7. Aprofundamento técnico

Com `n` linhas, a soma percorre cada linha uma vez. Tratando as operações decimais como limitadas pelo tamanho dos valores do domínio, custa `O(n)` em tempo e `O(1)` de acumuladores adicionais. A lista carregada por SQL já ocupa `O(n)` e deve ser incluída se você analisar a operação completa. A complexidade de uma operação decimal arbitrária depende também do número de dígitos.

No painel, `filter` percorre `n` ordens e produz até `n` referências. Para cada ordem, o código examina até quatro campos com `some`. Com tamanho dos textos limitado, o laço externo é linear. Para textos longos, normalização e busca da substring também têm custo. Esse raciocínio descreve processamento local, depois de a API já enviar a lista. Meça latência, tamanho da resposta e número de ordens antes de migrar a busca para o servidor.

`BigDecimal` combina um inteiro sem escala com a escala decimal. Por exemplo, 18990 com escala 2 representa 189,90. É imutável. `add` retorna um novo valor e `parts = parts.add(...)` substitui a referência. Duas representações como `1.0` e `1.00` podem comparar como mesmo valor via `compareTo` e diferir via `equals` pela escala. A oficina usa strings decimais ao serializar dinheiro e evita levar o total a `Number` no frontend. [BigDecimal no Java 21](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html).

## 8. Aplicação prática no projeto

Em `Workshop.detail`, os cabeçalhos dos orçamentos são mapeados para `Quote`. Cada transformação lê os itens da versão e calcula os subtotais. O portal usa `QuoteSummary`, em `frontend/src/OrderDetail.tsx`, para exibir os valores retornados pelo backend. `frontend/src/types.ts`, função `money`, separa as partes do valor decimal, formata a parte inteira como `BigInt` e preserva os centavos.

`Workshop.prepareItems` resolve outro problema. A entrada é uma lista de linhas. O `HashMap<Long, Integer>` guarda a quantidade por peça. `putIfAbsent` detecta duplicatas e as quantidades já usadas são verificadas com `getOrDefault`. O mapa preserva quantidades por chave, enquanto a lista `items` preserva a sequência das linhas. Veja [backend/src/main/java/br/com/oficina/Workshop.java](../../../backend/src/main/java/br/com/oficina/Workshop.java#L140).

## 9. Análise do código-fonte

Trecho real de `backend/src/main/java/br/com/oficina/Workshop.java`, classe `Workshop`, método `toQuote`. Veja [o método](../../../backend/src/main/java/br/com/oficina/Workshop.java#L76).

```java
BigDecimal parts = new BigDecimal("0.00");
BigDecimal labor = new BigDecimal("0.00");
for (QuoteItem item : items) {
    if (item.partId() == null) {
        labor = labor.add(item.getTotal());
    } else {
        parts = parts.add(item.getTotal());
    }
}
```

O `SELECT` anterior lê apenas os itens da ordem e versão. Ambos os acumuladores começam em zero decimal. `partId() == null` identifica mão de obra, coerente com a chave estrangeira opcional na migração. `QuoteItem.getTotal`, em `backend/src/main/java/br/com/oficina/Models.java`, multiplica preço por quantidade. Ao final, `parts.add(labor)` produz o total na construção do retorno. Uma soma inadvertida com os valores atuais do catálogo alteraria o histórico de um orçamento aprovado.

Trecho real de `frontend/src/Dashboard.tsx`, função `Dashboard`. Veja [o componente](../../../frontend/src/Dashboard.tsx#L14).

```typescript
const needle = term.toLocaleLowerCase('pt-BR').trim()
const rows = query.data?.filter(order => (!stage || order.stage === stage) &&
  [String(order.id), order.model, order.plate, order.customer].some(value => value.toLocaleLowerCase('pt-BR').includes(needle)))
```

A primeira linha normaliza caixa e espaços nas extremidades do termo. `?.` só executa `filter` quando há dados. A ordem precisa corresponder à etapa escolhida ou a um filtro de etapa vazio. Algum dos quatro valores precisa conter o termo. Convertendo o ID em string, a busca parcial pode encontrar `104` dentro de `1045`. Um termo vazio casa com qualquer texto, então mantém as ordens que passam pelo filtro de etapa. A normalização não remove acentos. O estado vazio é um array de comprimento zero. O estado sem dados ainda disponíveis pode ser `undefined`.

## 10. Fluxos e diagramas

```mermaid
flowchart LR
    A["Itens persistidos da ordem e versão"] --> B["Preço × quantidade por linha"]
    B --> C{"Existe partId?"}
    C -->|sim| D["Somar em peças"]
    C -->|não| E["Somar em mão de obra"]
    D --> F["Total = peças + mão de obra"]
    E --> F
    F --> G["Resposta decimal e formatação pt-BR"]
```

## 11. Boas práticas

Escreva exemplos com dados vazios, um item, múltiplos itens e o último item relevante. Declare quais partes do custo desconsiderou. Trate dinheiro como valor de domínio com precisão, escala e regra de arredondamento explícitas quando houver divisão.

## 12. Erros comuns

- Esquecer de guardar o retorno de `BigDecimal.add`.
- Usar igualdade por referência para procurar texto em Java.
- Tratar duas passagens sequenciais lineares como `O(n²)`.
- Usar `parseFloat` para valores que precisam conservar precisão decimal.
- Trocar uma lista por um mapa e perder ordenação ou duplicatas significativas.

## 13. Aplicação no mercado de trabalho

Uma tarefa de relatório exige escolher onde filtrar e agregar. Com dados já carregados, uma lista pode ser suficiente. Com milhões de registros, o banco tem filtros, agregações e índices que evitam transferir o conjunto inteiro. Antes da proposta, descubra se a demora está na consulta, na rede ou na renderização.

## 14. Exercícios de fixação

1. Calcule subtotais para duas peças a 189,90 cada e uma hora a 150,00.
2. Explique a diferença entre `rows === undefined` e `rows.length === 0`.
3. Modele presença de peças, quantidade por peça e ordem de exibição. Escolha uma estrutura para cada consulta.

## 15. Desafios práticos

| Nível e contexto | Objetivo, requisitos e conhecimentos | Restrições, aceite e validação | Dicas progressivas |
| --- | --- | --- | --- |
| Iniciante • conferir orçamento | Execute o exemplo de centavos com entradas do enunciado e inclua lista vazia. | Acerte 33.990 centavos com os itens originais e zero em lista vazia. Trace as variáveis. | Faça uma tabela com iteração, subtotal e acumuladores. |
| Intermediário • pedido de busca por placa sem hífen | Escreva uma função isolada que normalize placas com e sem hífen usando duas ordens fictícias. | `BRA-2E19` e `bra2e19` devem achar a mesma ordem. Preserve a busca por nome no desenho, e compare casos vazios e uma placa diferente. | Separe normalizador de placa do normalizador de texto. Combine critérios com `some` ou `\|\|`. |
| Avançado • preparação de orçamento | Modele soma de uso por peça e detecte limite aceito usando mapas. | Some registros da mesma peça em duas versões. Teste limite de igualdade e o primeiro valor acima. | Use ID como chave e acumule com valor inicial zero. Compare após agregar. |
| Profissional • painel lento com grande volume | Elabore uma medição reproduzível para 1.000, 10.000 e 100.000 ordens sintéticas. | Use o mesmo filtro e várias repetições. Entregue mediana, volume, hipótese e uma próxima medida, sem alterar a API do projeto. | Separe custo de gerar os dados e filtrar. Compare depois com hipótese de filtro e paginação SQL. |

## 16. Perguntas de entrevista técnica

- Por que um mapa ajuda a acumular consumo por peça?
- Como explica o custo de uma busca que percorre todas as ordens e examina até quatro campos?

## 17. Resumo do conteúdo

Coleções servem a diferentes formas de acesso. A oficina usa listas para sequência, mapas para procurar quantidades e decimais para consistência monetária. Um modelo de custo é útil quando suas hipóteses ficam claras.

## 18. Checklist de conhecimentos adquiridos

- [ ] Escolho lista, mapa ou conjunto com justificativa.
- [ ] Tracei `filter`, `some` e um acumulador.
- [ ] Separei custo de rede, banco e processamento local.
- [ ] Calculei subtotal e total sem perder centavos.

## 19. Referências para aprofundamento

[Array.prototype.filter na MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter) · [BigDecimal no Java 21](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html) · [Soluções comentadas](../solucoes/02-02-colecoes.md).
