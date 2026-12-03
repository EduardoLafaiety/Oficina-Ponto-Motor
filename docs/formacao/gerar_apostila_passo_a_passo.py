"""Gera uma apostila introdutória com código editável e capturas reais do VS Code."""
from pathlib import Path
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
OUT = HERE / "Apostila-completa-Oficina-Ponto-Motor.docx"
INK = RGBColor(31, 45, 61)
BLUE = RGBColor(27, 86, 145)
GRAY = RGBColor(80, 91, 104)


def shade(paragraph, fill="F1F4F8"):
    ppr = paragraph._p.get_or_add_pPr()
    element = OxmlElement("w:shd")
    element.set(qn("w:fill"), fill)
    ppr.append(element)


def keep(paragraph):
    paragraph.paragraph_format.keep_with_next = True


def code(doc, label, lines, source=None):
    title = doc.add_paragraph(style="Caption")
    title.add_run(label).bold = True
    if source:
        title.add_run("  •  " + source)
    keep(title)
    for line in lines:
        p = doc.add_paragraph(style="Code")
        p.add_run(line if line else " ")
        shade(p)


def excerpt(doc, label, path, first, last):
    source = PROJECT / path
    lines = source.read_text(encoding="utf-8").splitlines()
    assert 0 < first <= last <= len(lines), (path, first, last)
    code(doc, label, lines[first - 1:last], f"{path}, linhas {first}–{last}")


def photo(doc, name, caption):
    original = HERE / "imagens-vscode" / name
    assert original.is_file(), original
    top = {
        "01-modelos.png": 0,
        "02-abertura-orcamento.png": 275,
        "03-envio-aprovacao.png": 245,
        "04-consumo-estoque.png": 370,
        "05-rotas-permissoes.png": 245,
        "06-portal-cliente.png": 380,
        "07-teste-estoque.png": 295,
    }[name]
    with Image.open(original) as source:
        # Recorta a janela real para ampliar o trecho explicado na aula.
        image = source.crop((0, top, min(1035, source.width), min(top + 450, source.height)))
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(buffer, width=Inches(6.55))
    keep(p)
    cap = doc.add_paragraph(caption, style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def p(doc, text):
    doc.add_paragraph(text)


def steps(doc, items):
    for number, item in enumerate(items, 1):
        paragraph = doc.add_paragraph(f"{number}. {item}")
        paragraph.paragraph_format.left_indent = Inches(.22)


def bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def lesson(doc, number, title, goal, action):
    doc.add_heading(f"Passo {number:02d} — {title}", level=1)
    p(doc, "Ao terminar este passo: " + goal)
    p(doc, ("No navegador: " if number == 11 else "No VS Code: ") + action)


def check(doc, question, answer):
    h = doc.add_paragraph(style="Heading 2")
    h.add_run("Confira se entendeu")
    p(doc, question)
    p(doc, "Resposta esperada: " + answer)


def add_page_number(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Oficina Ponto Motor  |  Guia passo a passo  |  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


doc = Document()
section = doc.sections[0]
section.page_height = Inches(11)
section.page_width = Inches(8.5)
section.top_margin = Inches(.72)
section.bottom_margin = Inches(.72)
section.left_margin = Inches(.85)
section.right_margin = Inches(.85)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Aptos"
normal.font.size = Pt(10.5)
normal.font.color.rgb = INK
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.14
for name, size in [("Title", 25), ("Heading 1", 17), ("Heading 2", 12)]:
    style = styles[name]
    style.font.name = "Aptos Display" if name == "Title" else "Aptos"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = BLUE
    style.paragraph_format.space_before = Pt(13)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.keep_with_next = True
for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")
code_style = styles.add_style("Code", 1)
code_style.font.name = "Consolas"
code_style.font.size = Pt(8)
code_style.font.color.rgb = INK
code_style.paragraph_format.space_after = Pt(0)
code_style.paragraph_format.line_spacing = 1.0
caption = styles["Caption"]
caption.font.name = "Aptos"
caption.font.size = Pt(8.5)
caption.font.color.rgb = GRAY
caption.paragraph_format.space_before = Pt(5)
caption.paragraph_format.space_after = Pt(7)
add_page_number(section)

cover = doc.add_paragraph(style="Title")
cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
cover.add_run("Oficina Ponto Motor\n")
cover.add_run("Aprenda o projeto passo a passo")
p(doc, "Uma apostila para iniciantes: abra o arquivo indicado, leia um trecho real de código, entenda o motivo e confirme o resultado na aplicação.")
p(doc, "Inclui capturas reais do VS Code, exemplos de Java, SQL, React e TypeScript, exercícios curtos e um roteiro completo da recepção à entrega.")
steps(doc, [
    "Execute o sistema com Docker Compose.",
    "No VS Code, use Arquivo > Abrir Pasta e escolha este projeto. Depois use Ctrl+P e digite o caminho curto de cada arquivo.",
    "Leia o código editável antes de olhar a foto. A foto ajuda a localizar o trecho no editor.",
    "Faça o pequeno exercício no fim de cada passo e confira a resposta.",
])
p(doc, "O projeto usa Java 21, Spring Boot, PostgreSQL, Flyway, React, TypeScript e Docker Compose. Os exemplos descrevem o código existente neste repositório; não é preciso alterar a aplicação para acompanhar a leitura.")
doc.add_page_break()

doc.add_heading("Mapa rápido da oficina", 1)
p(doc, "Pense em uma ordem de serviço como uma pasta que acompanha o veículo. O atendente abre a pasta. A oficina registra um preço. O cliente decide. O mecânico executa. O atendente registra a entrega.")
code(doc, "Caminho da informação", [
    "Navegador → React → /api → Spring Security → Api.java",
    "                                     ↓",
    "                             Workshop/Registry → PostgreSQL",
])
p(doc, "A URL /api é a entrada do backend. Api.java recebe a requisição. Registry.java cuida de cadastros e peças. Workshop.java aplica as regras da ordem. PostgreSQL guarda os dados. React mostra o resultado ao usuário.")
doc.add_heading("Arquivos que vamos abrir", 2)
bullets(doc, [
    "compose.yaml: inicia banco, API e interface.",
    "backend/src/main/java/br/com/oficina/Models.java: nomes das etapas e formato dos dados.",
    "backend/src/main/java/br/com/oficina/Registry.java: clientes, veículos e peças.",
    "backend/src/main/java/br/com/oficina/Workshop.java: regras do orçamento e da execução.",
    "backend/src/main/java/br/com/oficina/Api.java: rotas HTTP e permissões por papel.",
    "backend/src/main/resources/db/migration/V1__workshop.sql: tabelas do banco.",
    "frontend/src/OrderDetail.tsx: tela da ordem e decisão do cliente.",
    "backend/src/test/java/br/com/oficina/WorkshopFlowTest.java: provas automatizadas das regras.",
])

lesson(doc, 1, "Ligue o sistema", "você sabe iniciar a oficina e identificar cada contêiner.", "abra compose.yaml na raiz do projeto.")
p(doc, "Um contêiner é uma execução isolada de um serviço. Aqui há três: db (banco), api (Java) e web (interface). O Compose coordena a inicialização.")
excerpt(doc, "Os três serviços", "compose.yaml", 1, 12)
excerpt(doc, "API espera o banco", "compose.yaml", 18, 36)
code(doc, "Comandos no terminal, na raiz do projeto", [
    "docker compose --env-file .env.example up -d --build",
    "docker compose ps",
])
p(doc, "Abra http://localhost:8081. O primeiro comando monta as imagens e inicia os serviços; o segundo mostra se estão ativos. Se a API ainda estiver iniciando, consulte docker compose logs api.")
check(doc, "Por que existem três serviços?", "O banco persiste os registros; a API verifica regras e responde; o web serve a interface. Cada um tem sua responsabilidade.")

lesson(doc, 2, "Entenda os dados e as etapas", "você consegue ler um enum, um record e um cálculo monetário.", "abra backend/src/main/java/br/com/oficina/Models.java.")
p(doc, "Enum é uma lista fechada de nomes. Assim, a ordem não pode receber uma etapa escrita de qualquer jeito. Record é uma forma curta de declarar um conjunto de dados. BigDecimal representa dinheiro em decimal sem os erros típicos de float e double.")
excerpt(doc, "Papéis e etapas", "backend/src/main/java/br/com/oficina/Models.java", 13, 18)
excerpt(doc, "Preço de um item", "backend/src/main/java/br/com/oficina/Models.java", 33, 39)
photo(doc, "01-modelos.png", "Foto 1 — VS Code aberto em Models.java: papéis, etapas e registros.")
bullets(doc, [
    "Role limita os perfis a ATENDENTE, MECANICO e CLIENTE.",
    "Stage dá um nome único a cada etapa; por isso o backend pode comparar a etapa atual antes de agir.",
    "getTotal multiplica BigDecimal por uma quantidade inteira e devolve o subtotal daquela linha.",
])
p(doc, "Exemplo: duas peças de R$ 189,90 somam R$ 379,80. O método getTotal multiplica preço unitário por quantidade. O orçamento separa peças e mão de obra antes de somar tudo.")
code(doc, "Exemplo para raciocinar", [
    'BigDecimal preco = new BigDecimal("189.90");',
    "BigDecimal subtotal = preco.multiply(BigDecimal.valueOf(2));",
    "// subtotal = 379.80",
])
check(doc, "Se a ordem está AGUARDANDO_APROVACAO, o mecânico já pode executar?", "Não. A execução só começa depois da decisão APROVADA.")

lesson(doc, 3, "Cadastre cliente e veículo", "você entende por que o veículo pertence a um cliente e como a senha é protegida.", "abra Registry.java e V1__workshop.sql.")
p(doc, "O atendente informa nome, e-mail, telefone e senha. O backend grava o cliente e cria uma conta de portal ligada a ele. A senha não é guardada em texto puro: passwordHash usa BCrypt.")
excerpt(doc, "Cadastro do cliente", "backend/src/main/java/br/com/oficina/Registry.java", 38, 50)
excerpt(doc, "Vínculo no banco", "backend/src/main/resources/db/migration/V1__workshop.sql", 1, 22)
p(doc, "Depois, o atendente cadastra o veículo. O campo customer_id em vehicles aponta para o dono. É esse vínculo que permite descobrir o cliente da ordem sem aceitar um customerId arbitrário na abertura da ordem.")
excerpt(doc, "Cadastro do veículo", "backend/src/main/java/br/com/oficina/Registry.java", 82, 93)
check(doc, "Se alguém trocar o cliente no navegador antes de abrir a ordem, o backend usa esse dado?", "A abertura envia vehicleId. O dono é obtido pelo vínculo veículo → cliente no banco.")

lesson(doc, 4, "Abra uma ordem de serviço", "você encontra onde quilometragem e relato são gravados e onde nasce o histórico.", "abra Workshop.java e procure public long open.")
p(doc, "A ordem começa em ABERTA. O comando INSERT usa o identificador do veículo, a quilometragem e o relato. A chamada history grava o primeiro evento da linha do tempo.")
excerpt(doc, "Abertura e histórico", "backend/src/main/java/br/com/oficina/Workshop.java", 95, 104)
photo(doc, "02-abertura-orcamento.png", "Foto 2 — VS Code em Workshop.java: abertura da ordem e início do orçamento.")
p(doc, "@Transactional significa que a gravação da ordem e do histórico formam uma unidade. Se uma falhar, a outra é desfeita. É uma garantia importante para não haver ordem sem o primeiro registro de etapa.")
check(doc, "O que representa history(id, Stage.ABERTA, ...)?", "Um evento com etapa, observação, autor e horário. Ele permite reconstruir o caminho percorrido pela ordem.")

lesson(doc, 5, "Monte o orçamento", "você sabe diferenciar rascunho, versão enviada e valor calculado.", "em Workshop.java, localize toQuote e saveDraft; depois abra QuoteEditor.tsx.")
p(doc, "O atendente adiciona uma linha de peça e outra de mão de obra. O preço vem da entrada do orçamento, mas o total é calculado no backend. Uma linha sem partId é mão de obra; uma linha com partId é peça.")
excerpt(doc, "Total calculado no backend", "backend/src/main/java/br/com/oficina/Workshop.java", 81, 89)
code(doc, "Exemplo com os dados da demonstração", [
    "Peça: 1 × R$ 189,90 = R$ 189,90",
    "Mão de obra: 1 × R$ 150,00 = R$ 150,00",
    "Total: R$ 339,90",
])
p(doc, "saveDraft cria a versão 1 quando ainda não existe orçamento. Se o atendente altera uma versão já enviada, cria uma nova versão. Isso evita alterar os valores de algo que o cliente já decidiu.")
excerpt(doc, "Decisão entre editar e criar versão", "backend/src/main/java/br/com/oficina/Workshop.java", 106, 114)
excerpt(doc, "Dados enviados pelo editor", "frontend/src/QuoteEditor.tsx", 25, 39)
bullets(doc, [
    "expectedVersion informa qual versão estava na tela do atendente. Se ficou antiga, o backend pede recarga.",
    "replaceSentVersion deixa explícito que o atendente está substituindo um orçamento já enviado.",
    "unitPrice chega como texto decimal; o backend guarda o preço da linha na versão criada.",
])
check(doc, "Se a versão 1 foi aprovada e o preço muda, o que deve acontecer?", "O sistema cria a versão 2, mantém a versão 1 com seus valores originais e exige nova aprovação para executar.")

lesson(doc, 6, "Envie e aprove a versão certa", "você sabe por que a versão indicada na URL deve ser a vigente.", "em Workshop.java, procure send e decide; em Api.java, procure /decision.")
p(doc, "Enviar marca sent_at e coloca a ordem em AGUARDANDO_APROVACAO. O cliente vê a versão vigente no portal. A decisão salva o resultado, o autor e o horário.")
excerpt(doc, "Envio", "backend/src/main/java/br/com/oficina/Workshop.java", 173, 186)
excerpt(doc, "Decisão", "backend/src/main/java/br/com/oficina/Workshop.java", 188, 198)
photo(doc, "03-envio-aprovacao.png", "Foto 3 — VS Code em Workshop.java: envio e decisão por versão.")
bullets(doc, [
    "requireVersion impede decidir sobre uma versão que deixou de ser a atual.",
    "requireStage exige que a ordem esteja esperando a decisão.",
    "decided_at e decided_by guardam quando e quem decidiu.",
])
p(doc, "requireVersion compara a versão solicitada com currentVersion. Portanto, enviar aprovação para uma versão substituída falha, mesmo que alguém tente montar a requisição diretamente.")
check(doc, "O cliente guardou o link da versão 1, mas a oficina enviou a versão 2. O clique antigo deve funcionar?", "Não. A versão 1 continua no histórico, mas só a versão vigente pode receber a decisão.")

lesson(doc, 7, "Proteja os dados de cada cliente", "você distingue papel de titularidade.", "abra Api.java nas rotas de decisão e Workshop.java em lock.")
p(doc, "Papel responde 'o que posso fazer?'. Titularidade responde 'em qual ordem?'. @PreAuthorize exige o papel CLIENTE para decidir. O método lock liga ordem a veículo e cliente e limita a consulta ao cliente da sessão.")
excerpt(doc, "Permissão por papel", "backend/src/main/java/br/com/oficina/Api.java", 103, 115)
photo(doc, "05-rotas-permissoes.png", "Foto 4 — VS Code em Api.java: rotas e perfis autorizados.")
excerpt(doc, "Verificação do dono", "backend/src/main/java/br/com/oficina/Workshop.java", 247, 261)
p(doc, "A interface esconde ações de quem não pode usá-las, mas isso é apenas a experiência visual. A API verifica papel e dono novamente. Digitar outra URL não concede acesso a outra ordem.")
check(doc, "Por que @PreAuthorize sozinho não impede um cliente de aprovar a ordem de outro?", "Os dois têm papel CLIENTE. É preciso verificar o dono da ordem pelo vínculo no banco.")

lesson(doc, 8, "Execute, consuma peças e entregue", "você consegue explicar quando o estoque baixa e por que a entrega exige conclusão.", "abra Workshop.java nos métodos transition e consume.")
p(doc, "O mecânico inicia a execução apenas com orçamento aprovado. Durante a execução registra serviços realizados e uso real das peças. Aprovar um orçamento não diminui o estoque; a baixa acontece em consume.")
excerpt(doc, "Etapas da execução", "backend/src/main/java/br/com/oficina/Workshop.java", 200, 216)
excerpt(doc, "Validação e baixa", "backend/src/main/java/br/com/oficina/Workshop.java", 227, 245)
photo(doc, "04-consumo-estoque.png", "Foto 5 — VS Code em Workshop.java: limite aprovado e baixa do estoque.")
bullets(doc, [
    "approved é a quantidade autorizada na versão vigente.",
    "used soma as peças já usadas nesta ordem, inclusive em versões anteriores.",
    "O UPDATE condicional só baixa se houver saldo; o INSERT registra o uso real na mesma transação.",
])
p(doc, "O método compara uso acumulado + novo uso com a quantidade aprovada. Depois faz UPDATE parts somente se stock for suficiente. O INSERT em part_usage fica na mesma transação. Se a gravação falhar, a baixa também volta.")
check(doc, "O orçamento aprovou 2 peças e já foi usada 1. Pode lançar mais 2?", "Não. O total usado seria 3, acima das 2 unidades aprovadas.")

lesson(doc, 9, "Veja como o portal conversa com a API", "você acompanha o clique do cliente até a regra do backend.", "abra frontend/src/OrderDetail.tsx e frontend/src/api.ts.")
p(doc, "React desenha a tela a partir de dados. Quando o cliente clica em Aprovar, decide constrói o caminho da versão e chama run. A função api envia HTTP. O backend toma a decisão; o frontend recarrega a ordem e exibe a resposta.")
excerpt(doc, "A versão no botão", "frontend/src/OrderDetail.tsx", 75, 83)
excerpt(doc, "Botões de decisão", "frontend/src/OrderDetail.tsx", 97, 99)
excerpt(doc, "Requisição HTTP", "frontend/src/api.ts", 12, 30)
photo(doc, "06-portal-cliente.png", "Foto 6 — VS Code em OrderDetail.tsx: versão vigente e botões de decisão.")
bullets(doc, [
    "current identifica a versão atual entre as versões recebidas da API.",
    "canDecide só exibe os botões quando o papel é CLIENTE e a ordem espera aprovação.",
    "fetch envia a decisão; a API ainda verifica o papel, a titularidade e a versão.",
])
p(doc, "O token CSRF protege ações que mudam dados. A sessão fica no cookie; o navegador a envia na requisição. Um erro HTTP vira ApiError para a tela mostrar feedback. Loading, erro e resultado são estados diferentes de uma consulta.")
check(doc, "Por que o frontend não calcula e grava o total como fonte da verdade?", "O navegador pode ser alterado pelo usuário. O backend calcula o total a partir dos itens da versão armazenada.")

lesson(doc, 10, "Leia um teste como uma história", "você identifica entrada, ação, resultado e risco coberto.", "abra backend/src/test/java/br/com/oficina/WorkshopFlowTest.java.")
p(doc, "Um teste de integração executa a API e usa PostgreSQL. O cenário de falta de estoque cria uma ordem, aprova o orçamento, tenta consumir peças e observa o retorno HTTP e o saldo final.")
excerpt(doc, "Estoque insuficiente", "backend/src/test/java/br/com/oficina/WorkshopFlowTest.java", 132, 145)
photo(doc, "07-teste-estoque.png", "Foto 7 — VS Code em WorkshopFlowTest.java: estoque insuficiente e saldo intacto.")
p(doc, "expect(409) verifica conflito. A leitura do estoque em seguida confirma que nenhuma baixa indevida ocorreu. O mesmo arquivo testa acesso a ordem alheia, aprovação de versão substituída, revisão de orçamento aprovado e entrega.")
code(doc, "Comandos para testar, depois de criar o banco de teste", [
    "docker compose up -d --wait db",
    "docker compose exec -T db createdb -U oficina oficina_test",
    "cd backend",
    ".\\mvnw.cmd -B verify",
])
p(doc, "Se oficina_test já existir, o comando createdb avisará; siga para verify. Em Linux ou macOS, execute sh ./mvnw -B verify no lugar do .cmd.")
check(doc, "Um teste recebeu 409. Isso basta para provar que o estoque não mudou?", "Não. É preciso consultar o saldo e o registro de uso depois da tentativa.")

lesson(doc, 11, "Faça o percurso completo", "você consegue demonstrar a oficina sem editar código.", "abra http://localhost:8081 e use as contas fictícias do perfil dev.")
p(doc, "Todas as contas de demonstração usam a senha Oficina123!. Use uma base nova para que o saldo inicial seja o indicado.")
steps(doc, [
    "Entre como atendente@oficina.test. Abra Nova ordem, escolha Ana Ribeiro e o Polo BRA2E19, informe 64.300 km e um relato de freios.",
    "Monte um orçamento com 1 jogo de pastilhas FRE-014 por R$ 189,90 e mão de obra de substituição por R$ 150,00. Salve e envie a versão 1. Confira total de R$ 339,90.",
    "Saia e entre como cliente@oficina.test. Abra Minhas ordens, confira a versão 1 e aprove.",
    "Entre como mecanico@oficina.test. Observe o saldo da peça no catálogo. Inicie a execução, registre o serviço e o uso de 1 peça. Confira que o saldo caiu uma unidade.",
    "Conclua a ordem como mecânico. Entre como atendente e registre a entrega.",
    "Volte ao portal do cliente e releia o orçamento aprovado. Peças, mão de obra, total, autor e horário da decisão devem continuar visíveis.",
])
p(doc, "Agora experimente uma revisão em outra ordem: depois de enviar, crie nova versão. A versão anterior permanece consultável, e a nova versão espera uma nova decisão. Essa é a regra que impede executar um preço diferente daquele autorizado.")
check(doc, "Qual evento reduz o saldo da FRE-014?", "Registrar o uso da peça durante a execução, não o envio nem a aprovação do orçamento.")

lesson(doc, 12, "Continue estudando sem se perder", "você tem uma ordem de estudo para os conceitos mais amplos.", "volte aos arquivos indicados quando cada assunto aparecer.")
bullets(doc, [
    "Java e lógica: revise variável, condição, enum, record, List e BigDecimal em Models.java e Workshop.java.",
    "Orientação a objetos: observe como Api depende de Workshop e Registry e como cada classe concentra uma responsabilidade.",
    "Banco e SQL: relacione primary key, foreign key, JOIN, UPDATE e transação em V1__workshop.sql e Workshop.java.",
    "HTTP e segurança: associe GET a leitura, POST/PUT a escrita, 401 a sessão ausente, 403 a papel bloqueado e 409 a conflito de regra.",
    "React e TypeScript: siga um clique em OrderDetail.tsx, a chamada em api.ts e o retorno à tela.",
    "Testes e DevOps: rode verify, leia o nome do cenário, confira as asserções e use Compose para repetir o ambiente.",
])
p(doc, "Regra de estudo: para cada trecho, responda em voz alta o que entra, qual condição pode barrar a ação, o que muda no banco e o que a tela mostrará. Depois confirme no sistema ou em um teste.")
doc.add_heading("Glossário de bolso", 2)
bullets(doc, [
    "API: caminho por onde a interface pede dados ou ações ao backend.",
    "Backend: programa no servidor que verifica regras e acessa o banco.",
    "Frontend: interface executada no navegador.",
    "Transação: grupo de gravações que confirma junto ou desfaz junto.",
    "Versão do orçamento: fotografia numerada dos itens e preços enviados ao cliente.",
    "Migração: arquivo que cria ou modifica a estrutura do banco de forma controlada.",
    "Teste de integração: execução de uma ação real com API e banco para verificar seu efeito.",
])

doc.core_properties.title = "Oficina Ponto Motor — Aprenda o projeto passo a passo"
doc.core_properties.subject = "Guia didático de código Java, SQL e React"
doc.save(OUT)
print(OUT)
