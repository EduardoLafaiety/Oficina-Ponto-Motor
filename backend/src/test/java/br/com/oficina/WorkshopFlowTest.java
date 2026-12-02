package br.com.oficina;

import static org.assertj.core.api.Assertions.assertThat;

import java.net.CookieManager;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = {
        "workshop.staff-email=atendente@integration.test",
        "workshop.staff-password=Teste123!",
        "workshop.mechanic-email=mecanico@integration.test",
        "workshop.mechanic-password=Teste123!"
})
class WorkshopFlowTest {
    private static final String SCHEMA = "test_" + UUID.randomUUID().toString().replace("-", "");
    private static final JsonMapper JSON = new JsonMapper();
    private static final AtomicInteger SERIAL = new AtomicInteger();

    @LocalServerPort
    int port;

    private Session attendant;
    private Session mechanic;
    private CustomerAccount owner;
    private CustomerAccount other;

    @DynamicPropertySource
    static void database(DynamicPropertyRegistry properties) {
        String url = env("TEST_DB_URL", "jdbc:postgresql://localhost:15432/oficina_test");
        properties.add("spring.datasource.url", () -> url + (url.contains("?") ? "&" : "?") + "currentSchema=" + SCHEMA);
        properties.add("spring.datasource.username", () -> env("TEST_DB_USER", "oficina"));
        properties.add("spring.datasource.password", () -> env("TEST_DB_PASSWORD", "oficina_local"));
        properties.add("spring.flyway.default-schema", () -> SCHEMA);
    }

    @AfterAll
    static void removeTestSchema(@Autowired JdbcClient db) {
        db.sql("DROP SCHEMA IF EXISTS " + SCHEMA + " CASCADE").update();
    }

    @BeforeEach
    void authenticate() throws Exception {
        attendant = login("atendente@integration.test");
        mechanic = login("mecanico@integration.test");
        owner = customer();
        other = customer();
    }

    @Test
    void customerCanOnlySeeAndDecideOwnOrders() throws Exception {
        long ownOrder = open(owner);
        long foreignOrder = open(other);
        long part = part(10);
        quote(ownOrder, 0, false, part, 1, "120.50");
        quote(foreignOrder, 0, false, part, 1, "120.50");

        JsonNode orders = owner.session().get("/orders").json(200);
        assertThat(orders.size()).isEqualTo(1);
        assertThat(orders.get(0).get("id").asLong()).isEqualTo(ownOrder);
        owner.session().get(order(foreignOrder)).expect(404);
        owner.session().post(order(foreignOrder) + "/quotes/1/decision", Map.of("decision", "APROVADA")).expect(404);
        owner.session().get("/parts").expect(403);
        mechanic.post(order(ownOrder) + "/quotes/1/decision", Map.of("decision", "APROVADA")).expect(403);
        new Session().get(order(ownOrder)).expect(401);
        assertThat(detail(attendant, foreignOrder).get("order").get("stage").asString()).isEqualTo("AGUARDANDO_APROVACAO");
    }

    @Test
    void replacedVersionCannotBeApprovedAndDraftStaysPrivate() throws Exception {
        long id = open(owner);
        long part = part(10);
        quote(id, 0, false, part, 1, "120.50");
        draft(id, 1, true, part, 1, "130.00").expect(200);
        assertThat(detail(owner.session(), id).get("quotes").size()).isEqualTo(1);
        assertThat(detail(owner.session(), id).get("quotes").get(0).get("current").asBoolean()).isFalse();
        send(id, 2);

        decide(owner, id, 1, "APROVADA").expect(409);
        decide(owner, id, 2, "RECUSADA").expect(204);
        assertThat(detail(attendant, id).get("order").get("stage").asString()).isEqualTo("RECUSADA");
    }

    @Test
    void revisingAnApprovedQuoteKeepsTheSnapshotAndRequiresNewConsent() throws Exception {
        long id = open(owner);
        long part = part(10);
        quote(id, 0, false, part, 2, "120.50");
        decide(owner, id, 1, "APROVADA").expect(204);

        JsonNode accepted = detail(attendant, id).get("quotes").get(0);
        assertThat(accepted.get("total").asString()).isEqualTo("329.90");
        assertThat(accepted.get("approver").asString()).isEqualTo(owner.name());
        assertThat(accepted.get("decidedAt").isNull()).isFalse();

        quote(id, 1, true, part, 3, "135.30");
        mechanic.post(order(id) + "/actions", Map.of("action", "INICIAR")).expect(409);
        decide(owner, id, 1, "APROVADA").expect(409);
        JsonNode revised = detail(owner.session(), id).get("quotes");
        assertThat(revised.get(0).get("total").asString()).isEqualTo("494.80");
        assertThat(revised.get(0).get("decision").isNull()).isTrue();
        assertThat(revised.get(1).get("total")).isEqualTo(accepted.get("total"));
        assertThat(revised.get(1).get("items")).isEqualTo(accepted.get("items"));
        assertThat(revised.get(1).get("decidedAt")).isEqualTo(accepted.get("decidedAt"));
        assertThat(revised.get(1).get("approver")).isEqualTo(accepted.get("approver"));
        assertThat(revised.get(1).get("current").asBoolean()).isFalse();
        decide(owner, id, 2, "APROVADA").expect(204);
        mechanic.post(order(id) + "/actions", Map.of("action", "INICIAR")).expect(204);
    }

    @Test
    void insufficientStockAndOverBudgetLeaveStockAndUsageIntact() throws Exception {
        long id = open(owner);
        long part = part(2);
        quote(id, 0, false, part, 4, "15.00");
        start(id, owner);

        consume(id, part, 5).expect(409);
        assertThat(consume(id, part, 3).json(409).get("detail").asString()).contains("Estoque insuficiente");
        assertThat(stock(part)).isEqualTo(2);
        assertThat(detail(attendant, id).get("usage").size()).isZero();
        consume(id, part, 2).expect(204);
        assertThat(stock(part)).isZero();
        assertThat(detail(attendant, id).get("usage").get(0).get("quantity").asInt()).isEqualTo(2);
        draft(id, 1, true, part, 1, "16.00").expect(409);
    }

    @Test
    void deliversAnOrderAndKeepsItsApprovedPricesAndHistory() throws Exception {
        long id = open(owner);
        long part = part(12);
        quote(id, 0, false, part, 1, "189.90");
        assertThat(stock(part)).isEqualTo(12);
        start(id, owner);
        assertThat(stock(part)).isEqualTo(12);
        attendant.post(order(id) + "/actions", Map.of("action", "ENTREGAR")).expect(409);
        mechanic.post(order(id) + "/services", Map.of("description", "Pastilhas substituídas e freios testados.")).expect(204);
        consume(id, part, 1).expect(204);
        assertThat(stock(part)).isEqualTo(11);
        mechanic.post(order(id) + "/actions", Map.of("action", "ENTREGAR")).expect(403);
        mechanic.post(order(id) + "/actions", Map.of("action", "CONCLUIR")).expect(204);
        attendant.post(order(id) + "/actions", Map.of("action", "ENTREGAR")).expect(204);

        JsonNode result = detail(owner.session(), id);
        assertThat(result.get("order").get("stage").asString()).isEqualTo("ENTREGUE");
        assertThat(result.get("services").size()).isEqualTo(1);
        assertThat(result.get("usage").size()).isEqualTo(1);
        assertThat(result.get("history").size()).isEqualTo(7);
        JsonNode approved = result.get("quotes").get(0);
        assertThat(approved.get("partsTotal").asString()).isEqualTo("189.90");
        assertThat(approved.get("laborTotal").asString()).isEqualTo("88.90");
        assertThat(approved.get("total").asString()).isEqualTo("278.80");
        assertThat(approved.get("items").get(0).get("total").asString()).isEqualTo("189.90");
        assertThat(approved.get("decision").asString()).isEqualTo("APROVADA");
    }

    @Test
    void concurrentOrdersCannotConsumeTheSameLastUnit() throws Exception {
        long part = part(1);
        long first = open(owner);
        long second = open(other);
        quote(first, 0, false, part, 1, "18.00");
        quote(second, 0, false, part, 1, "18.00");
        start(first, owner);
        start(second, other);

        CountDownLatch release = new CountDownLatch(1);
        try (var workers = Executors.newFixedThreadPool(2)) {
            var one = workers.submit(() -> { release.await(); return consume(first, part, 1).status(); });
            var two = workers.submit(() -> { release.await(); return consume(second, part, 1).status(); });
            release.countDown();
            assertThat(List.of(one.get(20, TimeUnit.SECONDS), two.get(20, TimeUnit.SECONDS)))
                    .containsExactlyInAnyOrder(204, 409);
        }
        assertThat(stock(part)).isZero();
        assertThat(detail(attendant, first).get("usage").size() + detail(attendant, second).get("usage").size()).isEqualTo(1);
    }

    @Test
    void staleDraftEditsCannotPublishOldItemsOrReplaceASentVersionImplicitly() throws Exception {
        long id = open(owner);
        long part = part(10);
        draft(id, 0, false, part, 1, "30.00").expect(200);
        draft(id, 1, false, part, 1, "42.00").expect(200);
        attendant.post(order(id) + "/quotes/1/send", Map.of("revision", 1)).expect(409);
        attendant.post(order(id) + "/quotes/1/send", Map.of("revision", 2)).expect(204);
        draft(id, 1, false, part, 1, "54.00").expect(409);
        assertThat(detail(owner.session(), id).get("quotes").get(0).get("partsTotal").asString()).isEqualTo("42.00");
    }

    private CustomerAccount customer() throws Exception {
        int n = SERIAL.incrementAndGet();
        String name = "Cliente " + n;
        String email = "cliente" + n + "@integration.test";
        long id = attendant.post("/customers", Map.of("name", name, "email", email, "phone", "11999990000",
                "password", "Teste123!")).json(201).get("id").asLong();
        return new CustomerAccount(id, name, login(email));
    }

    private long open(CustomerAccount customer) throws Exception {
        String plate = "TST%04d".formatted(SERIAL.incrementAndGet());
        long vehicle = attendant.post("/vehicles", Map.of("customerId", customer.id(), "plate", plate,
                "model", "Volkswagen Polo", "modelYear", 2021)).json(201).get("id").asLong();
        return attendant.post("/orders", Map.of("vehicleId", vehicle, "mileage", 10000,
                "complaint", "Ruído ao frear")).json(201).get("id").asLong();
    }

    private long part(int stock) throws Exception {
        return attendant.post("/parts", Map.of("sku", "PT" + SERIAL.incrementAndGet(), "name", "Pastilha",
                "unitPrice", "15.00", "stock", stock)).json(201).get("id").asLong();
    }

    private int stock(long id) throws Exception {
        for (JsonNode part : attendant.get("/parts").json(200)) {
            if (part.get("id").asLong() == id) return part.get("stock").asInt();
        }
        throw new AssertionError("Peça não encontrada: " + id);
    }

    private JsonNode detail(Session session, long id) throws Exception {
        return session.get(order(id)).json(200);
    }

    private void quote(long id, int before, boolean replace, long part, int quantity, String price) throws Exception {
        draft(id, before, replace, part, quantity, price).expect(200);
        send(id, before + 1);
    }

    private Reply draft(long id, int before, boolean replace, long part, int quantity, String price) throws Exception {
        var payload = new java.util.HashMap<String, Object>();
        payload.put("expectedVersion", before == 0 ? null : before);
        payload.put("expectedRevision", before == 0 ? null : 1);
        payload.put("replaceSentVersion", replace);
        payload.put("items", List.of(Map.of("partId", part, "quantity", quantity, "unitPrice", price),
                Map.of("description", "Substituição das pastilhas", "quantity", 1, "unitPrice", "88.90")));
        return attendant.write("PUT", order(id) + "/draft", "application/json", JSON.writeValueAsString(payload));
    }

    private void send(long id, int version) throws Exception {
        attendant.post(order(id) + "/quotes/" + version + "/send", Map.of("revision", 1)).expect(204);
    }

    private Reply decide(CustomerAccount customer, long id, int version, String decision) throws Exception {
        return customer.session().post(order(id) + "/quotes/" + version + "/decision", Map.of("decision", decision));
    }

    private void start(long id, CustomerAccount customer) throws Exception {
        decide(customer, id, 1, "APROVADA").expect(204);
        mechanic.post(order(id) + "/actions", Map.of("action", "INICIAR")).expect(204);
    }

    private Reply consume(long id, long part, int quantity) throws Exception {
        return mechanic.post(order(id) + "/usage", Map.of("partId", part, "quantity", quantity));
    }

    private Session login(String email) throws Exception {
        Session session = new Session();
        session.write("POST", "/login", "application/x-www-form-urlencoded", "username=" + email + "&password=Teste123%21")
                .expect(204);
        return session;
    }

    private static String order(long id) {
        return "/orders/" + id;
    }

    private static String env(String key, String fallback) {
        return System.getenv().getOrDefault(key, fallback);
    }

    private record CustomerAccount(long id, String name, Session session) {}

    private record Reply(int status, String body) {
        void expect(int expected) {
            assertThat(status).as(body).isEqualTo(expected);
        }
        JsonNode json(int expected) {
            expect(expected);
            return JSON.readTree(body);
        }
    }

    private final class Session {
        private final HttpClient http = HttpClient.newBuilder().cookieHandler(new CookieManager())
                .connectTimeout(Duration.ofSeconds(5)).build();

        Reply get(String path) throws Exception {
            return exchange(request(path).GET().build());
        }

        Reply post(String path, Object data) throws Exception {
            return write("POST", path, "application/json", JSON.writeValueAsString(data));
        }

        Reply write(String method, String path, String type, String body) throws Exception {
            JsonNode token = get("/csrf").json(200);
            return exchange(request(path).header("Content-Type", type)
                    .header(token.get("headerName").asString(), token.get("token").asString())
                    .method(method, HttpRequest.BodyPublishers.ofString(body)).build());
        }

        private HttpRequest.Builder request(String path) {
            return HttpRequest.newBuilder(URI.create("http://localhost:" + port + "/api" + path))
                    .timeout(Duration.ofSeconds(10)).header("Accept", "application/json");
        }

        private Reply exchange(HttpRequest request) throws Exception {
            HttpResponse<String> response = http.send(request, HttpResponse.BodyHandlers.ofString());
            return new Reply(response.statusCode(), response.body());
        }
    }
}
