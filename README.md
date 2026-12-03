# Oficina Ponto Motor

Aplicação web em português do Brasil para acompanhar a ordem de serviço da recepção à entrega. A oficina monta os orçamentos e registra a execução. O cliente acompanha as próprias ordens e decide sobre a versão vigente pelo portal.

## Executar com Docker Compose

Na raiz do projeto, com o Docker em execução:

```sh
docker compose --env-file .env.example up -d --build
docker compose ps
```

Abra [Oficina Ponto Motor](http://localhost:8081). O Compose inicia o PostgreSQL 17, a API Spring Boot 4.0.10 em Java 21 e o frontend React 19, TypeScript e Vite 7 servido pelo Nginx. O Flyway executa as migrações quando a API inicia. O banco usa um volume persistente.

O arquivo [.env.example](.env.example) configura as portas locais 8081 e 15432 e ativa o perfil `dev`. Copie-o para `.env` para personalizar a instalação e use `docker compose up -d --build`. Para uma base sem registros fictícios, use um banco novo, deixe `APP_PROFILE` vazio e configure `WORKSHOP_STAFF_EMAIL`, `WORKSHOP_STAFF_PASSWORD`, `WORKSHOP_MECHANIC_EMAIL` e `WORKSHOP_MECHANIC_PASSWORD` antes da primeira inicialização. Cada par cria uma conta inicial se o e-mail ainda estiver livre.

Para parar os serviços e preservar o banco, use `docker compose down`. Para acompanhar a inicialização, use `docker compose logs -f api`.

## Contas de desenvolvimento

A senha de cada conta abaixo é `Oficina123!`. As contas e ordens fictícias são carregadas pelo perfil Spring `dev`.

| Perfil | E-mail | Ações |
| --- | --- | --- |
| Atendente | `atendente@oficina.test` | Cadastrar clientes, veículos e peças, repor estoque, abrir ordens, enviar orçamentos e registrar entregas |
| Mecânico | `mecanico@oficina.test` | Consultar ordens e peças, iniciar a execução, registrar serviços e consumo, concluir ordens |
| Cliente | `cliente@oficina.test` | Consultar as próprias ordens e aprovar ou recusar o orçamento disponível |
| Segundo cliente | `diego@oficina.test` | Conferir o isolamento entre contas |

O cadastro de cliente cria o acesso ao portal com o e-mail e a senha informados pelo atendente.

## Roteiro de demonstração

1. Como atendente, abra **Nova ordem** e selecione Ana Ribeiro e o Volkswagen Polo de placa **BRA2E19**. Informe **64.300 km** e descreva o problema nos freios. A ordem já preparada para a mesma cliente pode ser encontrada pela placa, na etapa **Aguardando aprovação**.
2. Na nova ordem, selecione **Montar orçamento**. Inclua 1 jogo de pastilhas dianteiras (FRE-014) por **R$ 189,90** e o serviço de substituição por **R$ 150,00**. Salve o rascunho e envie para aprovação. Confira **Versão 1**, os subtotais e **R$ 339,90** de total.
3. Saia e entre como cliente. Abra a ordem em **Minhas ordens**, confira a versão disponível e clique em **Aprovar orçamento**. A seção do orçamento exibe quem decidiu e quando.
4. Entre como mecânico. Confira o saldo de FRE-014 no **Catálogo de peças**. Abra a ordem, clique em **Iniciar execução**, registre a substituição e lance o uso de 1 unidade. Volte ao catálogo e confira a redução de uma unidade (de 12 para 11 em uma base nova).
5. Como mecânico, clique em **Concluir ordem**. Entre como atendente e clique em **Registrar entrega**.
6. Reabra a ordem no portal. Confira **Entregue** no cabeçalho e a versão aprovada com **R$ 189,90** em peças, **R$ 150,00** em mão de obra e **R$ 339,90** de total.

Para testar uma revisão, faça o passo 3 em outra ordem. Como atendente, selecione **Criar nova versão**, ajuste o orçamento, salve e envie. A versão anterior fica em **Versões anteriores** com os valores e a decisão originais. A execução fica bloqueada até que a versão vigente seja aprovada.

O Jeep Renegade **MEC7E52** demonstra falta de estoque. O orçamento aprovou quatro velas de ignição (IGN-022) e o catálogo começa com duas. Registre três unidades como mecânico e confira a mensagem de estoque insuficiente. O saldo e o histórico de peças usadas ficam intactos.

## Regras do fluxo

- **Aberta → Em orçamento → Aguardando aprovação → Aprovada ou Recusada.** Um orçamento enviado fica congelado. Uma revisão cria outra versão e exige nova decisão. Rascunhos ficam visíveis à oficina.
- **Aprovada → Em execução → Concluída → Entregue.** Uma revisão durante a execução preserva os registros já feitos e precisa incluir as quantidades de peças já consumidas.
- O backend deriva o cliente a partir do veículo vinculado à ordem e verifica a titularidade em consultas e decisões. A autenticação usa sessão, cookies HttpOnly, proteção CSRF e senhas BCrypt.
- O consumo grava a peça e faz a baixa em uma transação. A quantidade é limitada pelo saldo em estoque e pelo limite aprovado, descontado o consumo anterior da mesma ordem.
- O backend calcula preços e totais com `BigDecimal` e transmite valores monetários como strings decimais. O histórico de etapas registra a operação, o responsável e o horário.

## Desenvolvimento fora dos contêineres

Requer Java 21 e Node.js 24. Inicie o banco com `docker compose up -d db`. No PowerShell, em um terminal para a API:

```powershell
Set-Location backend
$env:SPRING_PROFILES_ACTIVE = 'dev'
.\mvnw.cmd spring-boot:run
```

Em outro terminal, a partir da raiz:

```sh
cd frontend
npm ci
npm run dev
```

Abra [Vite](http://localhost:5173). O Vite encaminha `/api` para a porta 8080. Para mudar a conexão do Spring, configure `DB_URL`, `DB_USER` e `DB_PASSWORD`. Em Linux ou macOS, use `SPRING_PROFILES_ACTIVE=dev sh ./mvnw spring-boot:run` no diretório `backend`.

## Testes e build

O comando `createdb` é necessário uma vez por volume do PostgreSQL. A suíte usa um esquema temporário próprio dentro de `oficina_test`.

```powershell
docker compose up -d --wait db
docker compose exec -T db createdb -U oficina oficina_test
Set-Location backend
.\mvnw.cmd -B verify
```

Em Linux ou macOS use `sh ./mvnw -B verify`. Para outro banco de testes, configure `TEST_DB_URL`, `TEST_DB_USER` e `TEST_DB_PASSWORD`.

Para rodar os testes dentro do contêiner Java 21, depois de criar `oficina_test`, execute na raiz:

```sh
docker build --target build -t oficina-java21-test ./backend
docker run --rm --network oficina_default -e TEST_DB_URL=jdbc:postgresql://db:5432/oficina_test oficina-java21-test ./mvnw -B verify
```

Os sete testes HTTP exercitam sessões reais e PostgreSQL. A cobertura inclui acesso a ordens de outro cliente, aprovação de versão substituída, revisão de orçamento aprovado, proteção contra gravação desatualizada do rascunho, estoque insuficiente, competição pela última unidade e histórico até a entrega.

O build do frontend está no estágio Node do Dockerfile. Para executá-lo separadamente, use `docker compose build web` ou `npm ci` e `npm run build` no diretório `frontend`.

## Apostila passo a passo

Para estudar o código como iniciante, abra a [apostila em PDF](docs/formacao/Apostila-completa-Oficina-Ponto-Motor.pdf) ou a [versão editável em Word](docs/formacao/Apostila-completa-Oficina-Ponto-Motor.docx). O guia traz capturas reais do VS Code, exemplos comentados e um roteiro para acompanhar a ordem da recepção à entrega.
