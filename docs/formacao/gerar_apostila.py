"""Consolida a formação em um documento Word legível de ponta a ponta."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Apostila-completa-Oficina-Ponto-Motor.docx"
NAVY = RGBColor(29, 36, 48)
RUST = RGBColor(188, 61, 32)
MUTED = RGBColor(88, 99, 117)

modules = [
 (3,"Java 21", "Models.java, Workshop.java", "A JVM carrega bytecode compilado pelo JDK 21. Primitivos como int guardam valores, referências apontam para objetos. String é imutável. Records sintetizam construtor, acesso e igualdade por componentes. Enums limitam os estados e ações a nomes definidos.", "Em Models.QuoteItem.getTotal, BigDecimal multiplica preço por quantidade. Em Workshop.toQuote, add devolve um novo valor. No fluxo real, dados vêm de SQL, são mapeados para records e serializados em JSON. List mantém a ordem, Map associa peça à quantidade e Optional representa resultado ausente da consulta.", "new BigDecimal(\"189.90\").multiply(BigDecimal.valueOf(2)) produz 379.80. Uma String decimal evita criar o valor por aproximação binária. OffsetDateTime registra instante com deslocamento, enquanto o navegador formata em pt-BR.", "Virtual threads são uma opção do Java 21 para tarefas bloqueantes em alta concorrência. Este projeto usa a configuração padrão do servidor. Antes de mudar threads, meça conexões, latência e limites do banco. O coletor de lixo libera objetos inalcançáveis, enquanto conexões precisam de fechamento gerenciado pelo pool."),
 (4,"Orientação a objetos", "Registry.java, Workshop.java, Api.java", "Objetos combinam estado e comportamento. A composição permite a Workshop depender de Registry e JdbcClient. Encapsulamento protege decisões dentro de operações. Coesão mede se uma classe trata responsabilidades relacionadas. Acoplamento mede o quanto uma mudança exige alterar outras classes.", "Api recebe HTTP e delega. Registry administra cadastro e estoque. Workshop concentra o fluxo de ordem. As dependências entram pelo construtor e o Spring cria as instâncias. Models contém records de entrada e saída, com dados imutáveis por referência.", "Uma classe abstrata oferece comportamento parcial e uma interface define contrato. Nenhuma é requisito apenas para satisfazer uma regra. SOLID orienta revisões quando responsabilidades crescem. Uma extração de repositório pode ajudar se SQL e regras ficarem difíceis de testar, após observar esse custo.", "Polimorfismo permite chamar implementações pelo mesmo contrato. O projeto usa interfaces do Spring, como UserDetailsService. Herança de domínio seria dispensável para distinguir cliente e mecânico, pois o papel já é um enum associado à conta."),
 (5,"Domínio e regras de negócio", "Workshop.java, Models.java, V1__workshop.sql", "O domínio envolve cliente, veículo, ordem, orçamento, serviço e peça. A ordem atravessa ABERTA, EM_ORCAMENTO, AGUARDANDO_APROVACAO, APROVADA ou RECUSADA, EM_EXECUCAO, CONCLUIDA e ENTREGUE. A etapa determina operações permitidas.", "Workshop.saveDraft cria versão quando uma proposta enviada muda. Workshop.decide verifica versão vigente e espera por aprovação. Workshop.consume soma uso anterior e exige quantidade aprovada e saldo. Workshop.transition exige conclusão antes da entrega. O histórico é gravado com o ator.", "Necessidade: o cliente consente com um preço específico. Requisito: uma alteração gera outra versão. Modelagem: quotes tem chave composta por ordem e versão, quote_items guarda preços por versão. Implementação: saveDraft cria nova linha. Teste: revisingAnApprovedQuoteKeepsTheSnapshotAndRequiresNewConsent.", "DDD, Domain-Driven Design, oferece vocabulário e limites para modelar regras. Neste sistema não há agregados ou bounded contexts formalizados. Use essa teoria para avaliar responsabilidades sem atribuir estruturas inexistentes ao código."),
 (6,"Arquitetura", "Api.java, Workshop.java, Registry.java, App.tsx", "A solução é um backend monolítico Spring Boot, frontend React separado e PostgreSQL. O controller converte HTTP em chamada de caso de uso. Os serviços aplicam regras e executam SQL por JdbcClient. Nginx serve a interface e encaminha a API.", "Uma solicitação percorre React → Nginx → Spring Security → Api → Workshop ou Registry → PostgreSQL. A resposta retorna JSON, e o estado da tela é recarregado. Esse arranjo favorece seguir uma regra de ponta a ponta na escala atual.", "MVC descreve o tratamento web do Spring. Clean Architecture e arquitetura hexagonal propõem separar domínio de infraestrutura por interfaces e direção de dependências. Microsserviços adicionariam coordenação distribuída. Essas alternativas são teoria e poderiam ser avaliadas após necessidades mensuráveis.", "Design pattern é uma solução recorrente com contexto e trade-off. A injeção de dependências do Spring separa construção e uso dos serviços. Introduzir novas camadas sem necessidade adiciona pontos de navegação e configuração."),
 (7,"Spring Boot", "OficinaApplication.java, Api.java, SecurityConfig.java", "Spring Framework fornece contêiner de objetos, HTTP, transações e segurança. Spring Boot configura componentes de acordo com starters, propriedades e classes presentes. O Application Context cria beans e resolve dependências por construtor.", "@SpringBootApplication inicia varredura e auto configuração. @RestController marca respostas HTTP. @RequestMapping define prefixo, @GetMapping e @PostMapping ligam método e rota. @RequestBody desserializa JSON, @Valid aciona validação. @Service registra serviço. @Transactional usa proxy para abrir, confirmar ou desfazer transação.", "@PreAuthorize verifica papel antes do método. @Profile dev restringe dados fictícios. @Value lê propriedades. @RestControllerAdvice centraliza a tradução de erros. Requisições chegam ao filtro de segurança, passam pelo DispatcherServlet, encontram o controller e depois são serializadas.", "JPA e Hibernate são caminhos de persistência baseados em ORM. O projeto usa JdbcClient e SQL explícito, sem entidades JPA. Actuator e endpoints de observabilidade são possíveis extensões. Entenda a fronteira transacional antes de mover métodos, pois uma chamada interna pode evitar o proxy."),
 (8,"Banco de dados", "V1__workshop.sql, Registry.java, Workshop.java", "PostgreSQL guarda dados em tabelas ligadas por chaves primárias e estrangeiras. Flyway aplica a migração V1. Constraints recusam estados impossíveis como estoque negativo. Índices aceleram buscas conforme as consultas e o volume.", "customers liga accounts e vehicles. vehicles liga orders. orders aponta para a versão vigente de quotes. quote_items guarda descrições e valores históricos. part_usage registra consumo e order_history registra etapas. JOIN recompõe uma visão da ordem sem duplicar o vínculo no pedido HTTP.", "ACID significa atomicidade, consistência, isolamento e durabilidade. Em consume, o UPDATE condicional diminui stock e o INSERT grava o uso na mesma transação. O bloqueio FOR UPDATE OF o serializa comandos da mesma ordem. O teste concorrente disputa a última unidade.", "Normalização separa dados por responsabilidade. O preço copiado no item do orçamento é um snapshot deliberado. ORM, lazy loading, eager loading e N+1 são conceitos comparativos. O detalhe atual consulta itens uma vez por versão, um ponto mensurável antes de otimizar."),
 (9,"APIs REST", "Api.java, ApiProblem.java, frontend/src/api.ts", "Uma API define como programas trocam dados. A aplicação usa HTTP, JSON, caminhos para recursos e ações explícitas. GET lê, POST abre ou executa operações e PUT salva o rascunho. Path parameters identificam ordem e versão, e o query parameter stage filtra a lista.", "GET /api/orders/{id} devolve detalhe. PUT /api/orders/{id}/draft recebe itens e expectativas de versão e revisão. POST /api/orders/{id}/quotes/{version}/decision recebe APROVADA ou RECUSADA. 204 significa sucesso sem corpo. 400 indica entrada inválida, 401 falta de autenticação, 403 falta de autorização, 404 recurso inacessível e 409 conflito.", "A requisição sai de QuoteEditor, api.ts inclui token CSRF, Nginx encaminha, Security autentica, Api valida, Workshop bloqueia e altera linhas, e a resposta aciona reload da tela. O JSON de moeda é decimal em string.", "Idempotência importa em retries de escrita. O código impede algumas repetições por etapa, mas não implementa chave de idempotência genérica. Paginação, ordenação no servidor, OpenAPI e integrações externas ficam como exercícios futuros."),
 (10,"Frontend React e laboratório Angular", "frontend/src/App.tsx, api.ts, Dashboard.tsx, QuoteEditor.tsx", "HTML estrutura a página, CSS define apresentação e JavaScript executa interações no navegador. TypeScript verifica tipos durante o build. React monta componentes e atualiza a interface quando estado ou propriedades mudam. Vite constrói e serve o frontend em desenvolvimento.", "App lê a sessão e escolhe a tela pelo fragmento da URL. useQuery faz GET com cancelamento e estados de carregamento e erro. useAction coordena operações e feedback. Dashboard filtra ordens recebidas e QuoteEditor constrói linhas do orçamento. O backend valida todas as regras críticas.", "Angular não está instalado neste projeto. No laboratório Angular, substitua um componente React por component e template, use service com HttpClient, routing para navegação, form reativo para o orçamento, signal para estado local e Observable para a resposta assíncrona. Um guard melhora navegação, e a autorização continua no backend.", "Compare o fluxo de dados em React e Angular com os mesmos contratos HTTP. Em ambos, use rótulos, foco, teclado, estados vazio e falha. Evite tratar tipagem TypeScript como validação de dado recebido do servidor."),
 (11,"Segurança", "SecurityConfig.java, Api.java, Workshop.java", "Autenticação identifica a conta e autorização decide o acesso. Spring Security guarda a sessão no servidor e envia cookie HttpOnly, SameSite Lax. BCrypt armazena hash de senha. CSRF exige token em comandos para reduzir requisições indevidas feitas pelo navegador.", "Api restringe ações por papel. Workshop.orders filtra por customer_id e Workshop.lock resolve a titularidade pelo veículo em operações. Uma chamada direta a outra ordem recebe 404. SQL parametrizado evita concatenar entradas na consulta e reduz risco de injeção.", "JWT, OAuth 2.0 e OpenID Connect são alternativas para cenários de identidade e integração. CORS controla leitura entre origens. XSS exige atenção à renderização e às entradas exibidas. O mesmo host via Nginx simplifica a sessão local.", "O Compose local usa HTTP. Em produção, projete TLS, cookie Secure, segredos externos, backup e política de contas. Revise OWASP Top 10 contra ameaças concretas e teste sempre acesso horizontal entre clientes."),
 (12,"Qualidade e testes", "WorkshopFlowTest.java", "Teste é uma observação automatizada de comportamento, com entrada, ação e resultado esperado. A suíte existente sobe servidor Spring em porta aleatória, usa sessões HTTP reais e um esquema PostgreSQL temporário. Os sete testes cobrem autorização, versão, estoque, concorrência e entrega.", "customerCanOnlySeeAndDecideOwnOrders verifica isolamento. replacedVersionCannotBeApprovedAndDraftStaysPrivate verifica versão. insufficientStockAndOverBudgetLeaveStockAndUsageIntact confere saldo e ausência de uso após falha. concurrentOrdersCannotConsumeTheSameLastUnit disputa uma unidade.", "Testes unitários isolam decisões rápidas. Testes de integração verificam fronteiras e banco. Ponta a ponta exercita navegador. Mockito, Testcontainers, TDD e BDD são técnicas para estudar conforme a necessidade, e não dependências do projeto-base.", "DRY evita duplicação com custo real, KISS favorece solução compreensível e YAGNI adia recursos sem demanda. Em revisão, procure cenários não testados, migração insegura e nomes que escondem efeitos. Cobertura percentual por si só não demonstra correção."),
 (13,"Git e colaboração", ".gitignore, README.md", "Git registra snapshots e permite trabalho paralelo em branches. Commit deve deixar uma mudança compreensível. Merge integra histórias, rebase reaplica commits e conflitos pedem decisão sobre a intenção de cada alteração.", "O projeto tem branch main e código publicado no GitHub. Um fluxo de equipe começa por ticket com critérios, branch pequena, implementação, testes, pull request e revisão. O README orienta quem precisa reproduzir o ambiente.", "Conventional Commits é uma convenção de mensagens, como feat e fix, útil quando a equipe automatiza changelog. O commit-base usa uma mensagem descritiva sem essa convenção. Issues e PRs são recursos de colaboração, não arquivos do código-base.", "Simule duas branches alterando o feedback de erro. Leia o conflito, reconcilie os dois objetivos, execute teste e descreva a decisão no PR. Evite resolver só pela ordem das linhas ou forçar push sobre trabalho compartilhado."),
 (14,"Docker e ambientes", "compose.yaml, backend/Dockerfile, frontend/Dockerfile, frontend/nginx.conf", "Imagem é pacote de arquivos e configuração. Contêiner é sua execução isolada. Compose declara db, api e web. A porta 8081 do host alcança Nginx na 80, a API usa 8080 na rede e o banco usa 5432 internamente e 15432 no host.", "O volume workshop-data conserva dados do PostgreSQL. O backend compila em imagem JDK 21 e roda em JRE 21. O web compila com Node 24 e serve os arquivos com Nginx. .env.example configura valores locais e APP_PROFILE=dev ativa demonstração.", "Em desenvolvimento fora do Compose, Maven Wrapper executa Spring Boot e Vite serve o navegador. Nginx e Vite encaminham /api, cada um no seu ambiente. Os nomes api e db são resolvidos pela rede Compose.", "Uma máquina virtual inclui sistema operacional convidado. Contêiner compartilha o kernel do host de execução. Load balancer distribui tráfego entre instâncias e não está configurado aqui. Produção exige planejar segredos, TLS, backups e verificação de prontidão."),
 (15,"Cloud e DevOps", "compose.yaml, README.md", "IaaS oferece infraestrutura virtual, PaaS entrega plataforma gerenciada e SaaS fornece software pronto. AWS, Azure e Google Cloud oferecem serviços dessas classes. Região e zona afetam latência, disponibilidade e custo.", "O projeto atual executa localmente com Compose. Para homologação, avalie imagem versionada, PostgreSQL gerenciado, armazenamento de segredos, endpoint HTTPS, migrações antes do tráfego, backup e smoke test. Escolha depois de estimar carga, orçamento e recuperação desejada.", "CI executa build e testes a cada mudança. CD prepara ou entrega versões controladas. GitHub Actions, Terraform e Kubernetes são conteúdos de estudo e não existem na árvore do commit-base. Uma pipeline didática pode compilar Java 21, criar banco de teste, rodar verify e construir frontend.", "Em rollback, reflita sobre compatibilidade da migração com a versão anterior da API. Escala horizontal multiplica réplicas e exige decidir onde a sessão fica. Custos incluem compute, banco, armazenamento, tráfego, observabilidade e tempo operacional."),
 (16,"Observabilidade e desempenho", "ApiProblem.java, Workshop.java, compose.yaml", "Logs narram eventos, métricas quantificam comportamento e traces correlacionam etapas de uma requisição. Um health check mede condição definida. O Compose verifica pg_isready do banco, enquanto a API inicia por dependência dele.", "Para investigar 502, verifique se Nginx respondeu, se api iniciou, se db está saudável e qual foi a primeira exceção. Para lentidão em detalhe, conte consultas por versão, tempo no banco e tamanho do JSON. Faça uma hipótese e uma medição antes de mudar código.", "OpenTelemetry, Prometheus, Grafana e Redis são alternativas futuras. Cache cria problema de invalidação. Mensageria desacopla tarefas assíncronas, mas exige entrega, ordem e retries. Circuit breaker evita chamadas repetidas a dependência em falha. Nenhum desses mecanismos está implementado no código-base.", "Timeout define quanto esperar. Retry pode duplicar uma escrita sem idempotência. Em consumo de peça, repetir a chamada pode lançar a peça outra vez se o limite permitir. Projete identificador da operação antes de introduzir retry automático."),
 (17,"Engenharia de software e carreira", "README.md, WorkshopFlowTest.java", "O ciclo profissional começa por entender a necessidade, esclarecer fronteiras, propor critério de aceitação, implementar uma fatia, testar e comunicar resultado. Scrum e Kanban organizam fluxo de trabalho, mas não substituem decisão técnica.", "Uma história para o sistema pode ser: como cliente, quero decidir sobre o orçamento vigente para saber o preço autorizado. Critérios: ver versão e total, impedir acesso a outra ordem, rejeitar versão substituída e registrar autor e horário. Os testes de integração tornam esses critérios observáveis.", "Um desenvolvedor júnior cresce ao reproduzir falhas e explicar mudanças pequenas. Um pleno sustenta decisões de módulo e antecipa efeitos. Um sênior coordena trade-offs sistêmicos, riscos e equipe. Esses níveis variam conforme a empresa e devem ser avaliados por evidência de trabalho.", "Em entrevista, narre o caminho de uma ação da tela ao banco, a hipótese para um erro e como testou. Em system design, estabeleça carga, dados, segurança, custo e recuperação antes de escolher tecnologia."),
]

module_routes = {
    3: ["Fonte Java", "Bytecode", "JVM", "Resposta"],
    4: ["Api", "Workshop", "Registry", "Dados"],
    5: ["Recepção", "Aprovação", "Execução", "Entrega"],
    6: ["React", "Controller", "Serviço", "PostgreSQL"],
    7: ["Filtro", "Controller", "Bean", "Transação"],
    8: ["Cliente", "Veículo", "Ordem", "Orçamento"],
    9: ["Tela", "HTTP", "Regra", "Resposta"],
    10: ["Interação", "Estado", "Requisição", "Feedback"],
    11: ["Sessão", "Papel", "Titular", "Recurso"],
    12: ["Cenário", "Ação", "Resultado", "Regressão"],
    13: ["Ticket", "Branch", "Revisão", "Merge"],
    14: ["Navegador", "Nginx", "API", "Banco"],
    15: ["Commit", "Pipeline", "Entrega", "Rollback"],
    16: ["Sintoma", "Hipótese", "Métrica", "Correção"],
    17: ["Requisito", "Implementação", "Teste", "Entrega"],
}

module_challenges = {
    3: "Calcule o total de duas peças com BigDecimal e explique por que add exige atribuição.",
    4: "Desenhe as dependências entre Api, Workshop e Registry e justifique uma responsabilidade de cada.",
    5: "Monte a tabela de transições para aprovação, execução e entrega com um caso inválido.",
    6: "Siga uma requisição desde React até a tabela e identifique o método de cada camada.",
    7: "Explique o efeito de @Transactional em consume quando o INSERT falha após o UPDATE.",
    8: "Escreva um JOIN entre orders e vehicles e explique como o cliente é identificado.",
    9: "Especifique pedido e respostas da decisão de orçamento, incluindo 204, 404 e 409.",
    10: "Compare useQuery do React com um serviço Angular que consulta a mesma ordem.",
    11: "Teste uma leitura direta de ordem alheia e localize o controle do recurso no backend.",
    12: "Escolha um teste de WorkshopFlowTest e explique entrada, ação, asserção e risco coberto.",
    13: "Descreva um conflito de merge entre dois ajustes de mensagem e a decisão de resolução.",
    14: "Desenhe os três serviços do Compose com portas internas, portas do host e volume.",
    15: "Planeje uma pipeline com banco de teste, build e uma verificação de rollback.",
    16: "Investigue um 502 usando logs de web e api, status do banco e uma hipótese refutável.",
    17: "Escreva uma história de usuário com três critérios e evidência de teste para cada um.",
}

def shade(cell, color):
    properties = cell._tc.get_or_add_tcPr()
    fill = OxmlElement("w:shd")
    fill.set(qn("w:fill"), color)
    properties.append(fill)


def add_table(doc, rows):
    if len(rows) < 2:
        return
    parsed = [[part.strip().replace("`", "") for part in row.strip().strip("|").split("|")] for row in rows]
    parsed = [row for row in parsed if not all(set(cell) <= set("-: ") for cell in row)]
    width = max(map(len, parsed))
    table = doc.add_table(rows=0, cols=width)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for index, values in enumerate(parsed):
        cells = table.add_row().cells
        for col, value in enumerate(values):
            cell = cells[col]
            cell.text = value
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if index == 0:
                shade(cell, "1D2430")
            elif index % 2 == 0:
                shade(cell, "F3F5F8")
            for para in cell.paragraphs:
                para.style = doc.styles["Table Text"]
                for run in para.runs:
                    if index == 0:
                        run.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
        if index == 0:
            from docx.oxml import OxmlElement as Element
            header = Element("w:tblHeader")
            table.rows[-1]._tr.get_or_add_trPr().append(header)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def diagram(doc, labels):
    image = Image.new("RGB", (1500, 180), "white")
    draw = ImageDraw.Draw(image)
    font_path = "C:/Windows/Fonts/arial.ttf"
    font = ImageFont.truetype(font_path, 29)
    n = len(labels)
    width = (1440 - (n - 1) * 27) // n
    for index, label in enumerate(labels):
        x = 30 + index * (width + 27)
        draw.rounded_rectangle((x, 35, x + width, 140), radius=17,
                               fill="#1d2430" if index % 2 == 0 else "#bc3d20")
        box = draw.textbbox((0, 0), label, font=font)
        draw.text((x + (width - (box[2] - box[0])) / 2, 72), label, font=font, fill="white")
        if index < n - 1:
            draw.text((x + width + 3, 75), "→", font=font, fill="#586375")
    from io import BytesIO
    stream = BytesIO()
    image.save(stream, format="PNG")
    stream.seek(0)
    doc.add_picture(stream, width=Inches(6.5))


def add_markdown(doc, source):
    code = False
    language = ""
    diagram_lines = []
    table_rows = []
    for raw in source.splitlines():
        line = raw.strip()
        if line.startswith("| "):
            table_rows.append(line)
            continue
        if table_rows:
            add_table(doc, table_rows)
            table_rows = []
        if line.startswith("```"):
            if code and language == "mermaid":
                content = " ".join(diagram_lines)
                if "erDiagram" in content:
                    labels = ["Cliente", "Veículo", "Ordem", "Orçamento"]
                elif "stateDiagram" in content:
                    labels = ["Aberta", "Orçamento", "Execução", "Entregue"]
                elif "stock" in content or "UPDATE" in content:
                    labels = ["Validar", "Baixar", "Registrar", "Confirmar"]
                elif "Api.me" in content or "/api/me" in content:
                    labels = ["Navegador", "Segurança", "API", "Banco"]
                else:
                    labels = ["Interface", "API", "Regra", "Banco"]
                diagram(doc, labels)
                diagram_lines = []
            if not code:
                language = line.removeprefix("```")
            code = not code
            continue
        if not line:
            continue
        if code and language == "mermaid":
            diagram_lines.append(line)
        elif code:
            p = doc.add_paragraph(style="Code")
            p.add_run(raw)
            p.paragraph_format.keep_with_next = True
        elif line.startswith("# "):
            doc.add_heading(line[2:].replace("·", "—"), 1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], 2)
        elif line.startswith("### "):
            doc.add_heading(line[4:], 3)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], style="List Bullet")
        else:
            clean = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", line)
            clean = clean.replace("`", "")
            doc.add_paragraph(clean)
    if table_rows:
        add_table(doc, table_rows)

def make():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = section.bottom_margin = Inches(.78)
    section.left_margin = section.right_margin = Inches(.85)
    for name in ["Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "List Bullet"]:
        style = doc.styles[name]
        style.font.name = "Aptos" if name not in ["Title", "Heading 1", "Heading 2", "Heading 3"] else "Aptos Display"
        style.font.size = Pt(10.5 if name in ["Normal", "List Bullet"] else 22 if name == "Title" else 16 if name == "Heading 1" else 12)
        style.font.color.rgb = RUST if name in ["Title", "Heading 1"] else NAVY
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.15
        if name.startswith("Heading"):
            style.paragraph_format.keep_with_next = True
    for name in ["Code", "Table Text"]:
        if name not in doc.styles:
            from docx.enum.style import WD_STYLE_TYPE
            doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        doc.styles[name].font.name = "Consolas" if name == "Code" else "Aptos"
        doc.styles[name].font.size = Pt(8 if name == "Code" else 8.5)
        doc.styles[name].paragraph_format.space_after = Pt(2)
    cover = doc.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.space_before = Pt(90)
    cover.add_run("OFICINA PONTO MOTOR").font.color.rgb = RUST
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Formação em engenharia\nde software")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("Uma jornada pelo código real, da recepção à entrega")
    diagram(doc, ["Recepção", "Orçamento", "Execução", "Entrega"])
    doc.add_paragraph("Java 21, Spring Boot, PostgreSQL, React e estudo comparativo de Angular")
    doc.add_paragraph("Leia do início ao fim. Os capítulos 01 e 02 trazem exercícios e soluções comentadas. Os demais módulos apresentam fundamentos, aplicação no código e tarefas para aprofundamento. A análise usa o commit f104749 como referência.")
    doc.add_page_break()
    doc.add_heading("Como estudar com esta apostila", 1)
    for point in ["Leia a explicação simples e faça uma previsão antes de abrir o código.", "Procure o arquivo citado no projeto e siga entrada, decisão, gravação e resposta.", "Resolva o desafio com dados fictícios. Compare depois com a solução comentada.", "Registre o que conseguiu explicar sem consultar as notas e o que ainda precisa praticar."]:
        doc.add_paragraph(point, style="List Number")
    doc.add_heading("Sumário", 1)
    for item in ["Inventário técnico e roadmap", "01  Fundamentos da computação", "02  Lógica de programação"]:
        doc.add_paragraph(item)
    for n, title, *_ in modules:
        doc.add_paragraph(f"{n:02d}  {title}")
    doc.add_paragraph("Inclui inventário, roadmap, módulos 01 e 02, soluções, diagramas, glossário e desafio final.")
    for source in [ROOT/"00-roadmap/inventario-tecnico.md", ROOT/"00-roadmap/README.md", ROOT/"01-fundamentos-computacao/01-processos.md", ROOT/"01-fundamentos-computacao/02-redes-http.md", ROOT/"02-logica-programacao/01-decisoes.md", ROOT/"02-logica-programacao/02-colecoes.md"]:
        doc.add_page_break()
        add_markdown(doc, source.read_text(encoding="utf-8"))
    for number, title, files, basic, practice, example, advanced in modules:
        heading = doc.add_heading(f"Módulo {number:02d} — {title}", 1)
        heading.paragraph_format.page_break_before = True
        diagram(doc, module_routes[number])
        doc.add_heading("Objetivos e pré-requisitos", 2)
        doc.add_paragraph(f"Explique o conceito, localize a aplicação no código e consiga verificar uma alteração. Revise os módulos anteriores, especialmente lógica, rede e domínio. Consulte {files} no repositório anexo à etapa inicial.")
        doc.add_heading("Fundamentos", 2)
        doc.add_paragraph(basic)
        doc.add_heading("Aplicação no projeto", 2)
        doc.add_paragraph(practice)
        doc.add_heading("Exemplo progressivo e aprofundamento", 2)
        doc.add_paragraph(example)
        doc.add_paragraph(advanced)
        doc.add_heading("Exercícios", 2)
        doc.add_paragraph("Desafio do módulo. " + module_challenges[number])
        for label, ask in [("Iniciante", "Defina os termos centrais e encontre uma linha real que os exemplifique."),("Intermediário", "Desenhe o fluxo de dados da funcionalidade e um caso de erro."),("Avançado", "Proponha uma alteração pequena, inclua um teste de regressão e explique o efeito no banco ou contrato."),("Profissional", "Escreva um ticket com critérios de aceite, riscos, evidência de validação e plano de revisão.")]:
            doc.add_paragraph(f"{label}. {ask}", style="List Bullet")
        doc.add_paragraph("Pausa de aprendizagem. Feche o documento e explique em voz alta onde essa ideia aparece na oficina. Diga qual entrada mudaria para provar que você entendeu a regra.")
        doc.add_paragraph("Solução orientadora. Uma resposta suficiente aponta arquivo, entrada, decisão, saída e teste. Compare sua proposta com a regra existente, execute com dados fictícios e registre o que mudou. Uma melhoria futura exige evidência de necessidade, custo e alternativa.")
    for source in [ROOT/"diagramas/README.md", ROOT/"solucoes/README.md", *sorted((ROOT/"solucoes").glob("0*.md")), ROOT/"18-desafios-integradores/tickets-iniciais.md", ROOT/"18-desafios-integradores/desafio-final.md", ROOT/"glossario/README.md", ROOT/"entrevistas/README.md"]:
        add_markdown(doc, source.read_text(encoding="utf-8"))
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Oficina Ponto Motor  —  Formação em engenharia de software  —  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    doc.save(OUT)
    print(OUT)

if __name__ == "__main__":
    make()
