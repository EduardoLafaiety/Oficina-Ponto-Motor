# 1.2 · Redes, portas e HTTP no caminho até a oficina

## 1. Introdução

Uma página em branco, um erro de conexão e um `401` pedem investigações diferentes. Você vai usar o endereço da própria oficina para descobrir onde cada situação pode ocorrer.

## 2. Objetivos de aprendizado

Interprete uma URL, explique IP, DNS, porta e protocolo e acompanhe uma leitura HTTP até o backend. Diferencie transporte, HTTP e acesso ao recurso. Compare a rede dentro do Compose com as portas do host.

## 3. Pré-requisitos

[Capítulo 1.1](01-processos.md), terminal e um navegador. Para executar os laboratórios, use o Compose local de desenvolvimento descrito no [README](../../../README.md).

## 4. Fundamentos teóricos

| Conceito | O que faz e como funciona | Quando importa |
| --- | --- | --- |
| IP (Internet Protocol) | Endereça e encaminha pacotes entre interfaces de rede. `127.0.0.1` é loopback IPv4, tráfego que permanece no próprio ambiente de rede. | Identifica o destino de rede. O loopback dentro de um contêiner aponta para o contêiner, o que importa ao configurar o banco. |
| DNS (Domain Name System) | Resolve nomes e outros registros. O Docker Compose oferece resolução de nomes de serviço na rede do projeto. | Use `api` e `db` no Compose e evite fixar o IP que pode mudar após recriação. `localhost` normalmente é resolvido pelo ambiente local. |
| Porta | Número que ajuda a identificar a conexão e o serviço no endereço de rede. Num mapeamento Docker, a porta do host pode diferir da do contêiner. | Reconheça `8081:80` como entrada pelo host na 8081 encaminhada à 80 do contêiner. |
| TCP (Transmission Control Protocol) | Oferece um fluxo de bytes ordenado e confiável entre pontos de conexão. Permite detectar perda e retransmitir. | A oficina serve HTTP no arranjo local via TCP. HTTP/3 segue outro transporte, QUIC sobre UDP. |
| HTTP (Hypertext Transfer Protocol) | Define semântica de requisições e respostas, com método, alvo, campos de cabeçalho, status e conteúdo quando aplicável. | Serve documentos e APIs. O status é evidência de que um participante HTTP respondeu. |
| HTTPS | HTTP sobre uma conexão protegida por TLS (Transport Layer Security), que traz confidencialidade, integridade e autenticação do servidor mediante validação do certificado. | Use para transportar dados reais de autenticação. A oficina local usa HTTP e portas vinculadas ao loopback por padrão. |
| Cliente/servidor | O cliente inicia interação e o servidor atende. Um programa pode exercer ambos os papéis em conexões diferentes. | Nginx responde ao navegador e solicita à API. A API responde ao Nginx e atua como cliente do PostgreSQL. |

## 5. Analogias e explicações didáticas

Pense no IP como um endereço de prédio, na porta como a entrada de um setor, no DNS como um catálogo de nomes e na requisição HTTP como um formulário com finalidade e destino. O Nginx recebe o formulário e o encaminha. Uma entrada fechada representa falha antes da conversa. Um atendente que diz “identifique-se” representa uma resposta da aplicação.

## 6. Exemplos básicos

A URL (Uniform Resource Locator) `http://localhost:8081/#/ordens/1047` contém protocolo `http`, host `localhost`, porta `8081`, caminho `/` e fragmento `#/ordens/1047`. O navegador não envia o fragmento ao servidor. Depois de carregar a SPA (Single-Page Application), o React interpreta o fragmento e chama a API em outro endereço. O ID é demonstrativo e varia por volume.

```powershell
curl.exe -i http://localhost:8081/
curl.exe -i http://localhost:8081/api/me
```

Com os serviços prontos, espere `200` e HTML no primeiro comando. No segundo, espere `401`, sem cookie de autenticação. A opção `-i` mostra cabeçalhos e corpo. Cada chamada acima inicia sem cookies persistidos pelo comando anterior.

## 7. Aprofundamento técnico

Origem web combina esquema, host e porta. Trocar `http` por `https` ou `8081` por `8080` muda a origem. Com `fetch('/api' + path)`, o navegador usa a origem da página e o proxy encaminha o tráfego para o backend. Isso simplifica o uso de cookies. Uma arquitetura com origens diferentes precisa decidir como tratar CORS (Cross-Origin Resource Sharing), cookies e credenciais.

`Content-Type` informa como interpretar o corpo. `Accept` informa preferências de formato para a resposta. Já `401` expressa que a leitura exige autenticação. `403` pode expressar recusa de acesso, inclusive por token CSRF ausente ou inválido nas operações de escrita. `502` no proxy pode indicar que a API ainda não responde. Erro de conexão antes de um status HTTP pede, primeiro, diagnóstico de processo e porta.

HTTP é um contrato de mensagens. Sessões usam cookies para correlacionar requisições a estado guardado no servidor. O cliente recebe um identificador da sessão e o navegador o envia conforme regras do cookie. O curso estudará a diferença entre esse identificador e o token CSRF no módulo 11.

## 8. Aplicação prática no projeto

| De onde sai a conexão | Destino no Compose | Função |
| --- | --- | --- |
| Navegador no host | `localhost:8081` → `web:80` | Arquivos estáticos e entrada HTTP da API |
| Nginx no serviço `web` | `api:8080` | Encaminha pedidos sob `/api/` |
| JVM no serviço `api` | `db:5432` | Abre conexões JDBC com PostgreSQL |
| Cliente SQL no host | `localhost:15432` → `db:5432` | Inspeção local do banco |

No modo Vite, `frontend/vite.config.ts` redireciona `/api` para `http://localhost:8080`. A URL aparente no navegador continua sendo a do Vite. Consulte [redes no Docker Compose](https://docs.docker.com/compose/how-tos/networking/).

## 9. Análise do código-fonte

Trecho de `frontend/nginx.conf`, bloco `location /api/`, configuração sem método. Veja o [arquivo](../../../frontend/nginx.conf).

```nginx
location /api/ {
    resolver 127.0.0.11 valid=10s;
    set $backend http://api:8080;
    proxy_pass $backend;
    proxy_set_header Host $http_host;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

`location` seleciona o prefixo. `resolver` indica o DNS embutido do Docker no cenário desta configuração. `set` monta o destino e `proxy_pass` encaminha a requisição. As instruções finais enviam ao backend o host recebido e o protocolo observado pelo proxy. No outro bloco, `try_files` usa `index.html` como fallback para rotas sem arquivo correspondente.

Trecho de `frontend/src/api.ts`, função `api<T>`. Veja o [arquivo](../../../frontend/src/api.ts#L12).

```typescript
response = await fetch('/api' + path, {
  method, headers, signal,
  body: payload instanceof URLSearchParams ? payload : payload && JSON.stringify(payload),
})
```

`path` como `'/me'` gera `'/api/me'`. `await` aguarda a resposta sem bloquear a interface inteira. `signal` permite cancelar a espera de uma consulta. `body` é formulário quando o valor é `URLSearchParams` e JSON quando há um objeto comum. Em uma leitura, o corpo fica ausente. O tratamento seguinte testa `response.ok` e converte o erro HTTP em feedback. `fetch` pode resolver a Promise (resultado assíncrono) com uma resposta `401`, enquanto falhas de rede podem rejeitá-la.

Trecho de `backend/src/main/java/br/com/oficina/Api.java`, classe `Api`, método `me`. Veja o [arquivo](../../../backend/src/main/java/br/com/oficina/Api.java#L17).

```java
@GetMapping("/me")
Actor me(Principal principal) {
    return registry.actor(principal.getName());
}
```

O controller tem prefixo `/api`. `Principal` é a identidade que o Spring Security estabeleceu antes da chegada ao método. `registry.actor` lê o perfil cadastrado. Em acesso anônimo, o filtro responde `401` antes da chamada ao método. Em sessão válida, `Actor` é serializado como resposta JSON.

## 10. Fluxos e diagramas

```mermaid
sequenceDiagram
    participant N as Navegador
    participant P as Nginx
    participant S as Spring Security
    participant A as Api.me
    participant B as PostgreSQL
    N->>P: GET /api/me
    P->>S: GET /api/me com cabeçalhos
    alt sem sessão autenticada
        S-->>P: 401 com detalhe de erro
        P-->>N: 401
    else sessão autenticada
        S->>A: principal
        A->>B: SELECT conta por e-mail via Registry
        B-->>A: perfil
        A-->>P: 200 com Actor em JSON
        P-->>N: 200
    end
```

Exemplo didático de resposta anônima com campos relevantes do contrato:

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/problem+json;charset=UTF-8

{"status":401,"detail":"Entre na sua conta para continuar."}
```

## 11. Boas práticas

Comece do endereço que falhou. Confirme esquema, host e porta. No navegador, abra a aba Rede das ferramentas de desenvolvedor e observe método, caminho e status. Na documentação de um incidente, remova cookies e tokens das evidências.

## 12. Erros comuns

- Confundir `/api` com uma rota por fragmento.
- Usar `localhost` dentro da API para localizar o serviço `db`.
- Confundir `401` com porta fechada.
- Exibir tokens ou cookies ao copiar headers.
- Tratar resposta `204` como se ela sempre tivesse JSON para desserializar.

## 13. Aplicação no mercado de trabalho

Quando consumidores reportam indisponibilidade, a pessoa responsável precisa localizar qual componente respondeu e qual depende do próximo. A mesma linha de raciocínio orienta configuração de proxies, diagnóstico de incidentes e desenho de implantações.

## 14. Exercícios de fixação

1. Marque as partes de `http://localhost:8081/api/orders?stage=ABERTA`. Diga onde aparece o parâmetro de consulta.
2. Compare `401` com “conexão recusada”. Em qual situação você já sabe que houve resposta HTTP?
3. Explique por que Nginx usa `api:8080` mesmo quando o navegador acessa `localhost:8081`.

## 15. Desafios práticos

| Nível e contexto | Objetivo, requisitos e conhecimentos | Restrições, aceite e validação | Dicas progressivas |
| --- | --- | --- | --- |
| Iniciante • confusão entre página e API | Execute as duas leituras e descreva tipo de conteúdo e status. | Sem enviar credenciais. Anote `200` para HTML e `401` para a API protegida com a stack pronta. | Use `curl.exe -i`. Leia a primeira linha antes do corpo. |
| Intermediário • interface carrega e portal pede login | Na aba Rede, observe `/api/me` antes e depois de entrar com conta fictícia. | Preserve cookies e tokens fora do relatório. Mostre `401` antes e `200` depois, com método e caminho. | Use sessão anônima para reproduzir. Filtre a lista de requisições por `me`. |
| Avançado • acesso por origem diferente | Desenhe os fluxos no Compose e no Vite. Identifique qual configuração resolve cada conexão. | Inclua host, porta e origem aparente. Valide comparando `compose.yaml` e `vite.config.ts`. | Comece pelas portas publicadas. Em seguida trace o proxy. |
| Profissional • chamado de indisponibilidade | Receba evidências simuladas `200` na raiz e `502` na API. Escreva um diagnóstico com hipótese, verificações e mensagem para a equipe. | Trabalhe com evidência simulada. Inspecione o proxy e a API antes de propor ação sobre o banco. O roteiro deve manter local, hora e fatos observáveis. | Identifique quem pode responder `502`. Compare status e log da API na mesma janela. |

## 16. Perguntas de entrevista técnica

- O que muda quando uma chamada troca de porta, mas conserva o mesmo nome de host?
- Um proxy devolveu `502` e o arquivo estático chega ao navegador. Qual fronteira investigaria primeiro?

## 17. Resumo do conteúdo

Uma conexão local tem destino e porta. O proxy recebe a requisição e usa outra conexão para alcançar a API. O status do protocolo, o estado do processo e os logs ajudam a localizar a falha.

## 18. Checklist de conhecimentos adquiridos

- [ ] Distingo IP, DNS, porta, caminho, query e fragmento.
- [ ] Explico as portas do host e da rede interna do Compose.
- [ ] Separo falhas de transporte de respostas `401`, `403` e `502`.
- [ ] Rastreio `/api/me` do navegador ao controller e ao banco.

## 19. Referências para aprofundamento

[Semântica HTTP no RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) · [Introdução ao HTTP na MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview) · [Soluções comentadas](../solucoes/01-02-redes-http.md).
