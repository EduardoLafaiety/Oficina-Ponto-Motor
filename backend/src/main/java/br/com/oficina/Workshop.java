package br.com.oficina;

import static br.com.oficina.ApiProblem.*;
import static br.com.oficina.Models.*;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
class Workshop {
    private static final String ORDER_VIEW = """
            SELECT o.id, v.id AS vehicle_id, c.id AS customer_id, c.name AS customer, v.plate, v.model,
                   v.model_year, o.mileage, o.complaint, o.stage, o.current_version, o.opened_at
            FROM orders o JOIN vehicles v ON v.id = o.vehicle_id JOIN customers c ON c.id = v.customer_id
            """;

    private final JdbcClient db;
    private final Registry registry;

    Workshop(JdbcClient db, Registry registry) {
        this.db = db;
        this.registry = registry;
    }

    List<OrderRow> orders(Actor actor, Stage stage) {
        return db.sql(ORDER_VIEW + """
                WHERE (CAST(:customer AS bigint) IS NULL OR c.id = :customer)
                  AND (CAST(:stage AS varchar) IS NULL OR o.stage = :stage)
                ORDER BY o.id DESC
                """)
                .param("customer", actor.customerId())
                .param("stage", stage == null ? null : stage.name())
                .query(OrderRow.class).list();
    }

    @Transactional(readOnly = true, isolation = Isolation.REPEATABLE_READ)
    public Detail detail(long id, Actor actor) {
        OrderRow order = db.sql(ORDER_VIEW + " WHERE o.id = ?").param(id)
                .query(OrderRow.class).optional().orElseThrow(ApiProblem::missing);
        checkOwner(order.customerId(), actor);

        List<QuoteHeader> headers = db.sql("""
                SELECT q.version, q.revision, q.created_at, q.sent_at, q.decision, q.decided_at, a.name AS approver
                FROM quotes q LEFT JOIN accounts a ON a.id = q.decided_by
                WHERE q.order_id = ? AND (? OR q.sent_at IS NOT NULL)
                ORDER BY q.version DESC
                """).params(id, actor.role() != Role.CLIENTE).query(QuoteHeader.class).list();
        List<Quote> quotes = headers.stream().map(header -> toQuote(order, header)).toList();
        List<History> history = db.sql("""
                SELECT h.stage, h.note, a.name AS actor, h.occurred_at
                FROM order_history h JOIN accounts a ON a.id = h.actor_id WHERE h.order_id = ? ORDER BY h.id DESC
                """).param(id).query(History.class).list();
        List<Performed> services = db.sql("""
                SELECT s.description, s.version, a.name AS actor, s.occurred_at
                FROM services_performed s JOIN accounts a ON a.id = s.actor_id
                WHERE s.order_id = ? ORDER BY s.id DESC
                """).param(id).query(Performed.class).list();
        List<Usage> usage = db.sql("""
                SELECT u.part_id, i.description AS part_name, u.quantity, u.version, a.name AS actor, u.occurred_at
                FROM part_usage u JOIN accounts a ON a.id = u.actor_id
                JOIN quote_items i ON i.order_id = u.order_id AND i.version = u.version AND i.part_id = u.part_id
                WHERE u.order_id = ? ORDER BY u.id DESC
                """).param(id).query(Usage.class).list();
        return new Detail(order, quotes, history, services, usage);
    }

    private Quote toQuote(OrderRow order, QuoteHeader header) {
        List<QuoteItem> items = db.sql("""
                SELECT part_id, description, quantity, unit_price FROM quote_items
                WHERE order_id = ? AND version = ? ORDER BY id
                """).params(order.id(), header.version()).query(QuoteItem.class).list();
        BigDecimal parts = new BigDecimal("0.00");
        BigDecimal labor = new BigDecimal("0.00");
        for (QuoteItem item : items) {
            if (item.partId() == null) {
                labor = labor.add(item.getTotal());
            } else {
                parts = parts.add(item.getTotal());
            }
        }
        return new Quote(header.version(), header.revision(), header.createdAt(), header.sentAt(),
                header.decision(), header.decidedAt(), header.approver(),
                Objects.equals(order.currentVersion(), header.version()), items, parts, labor, parts.add(labor));
    }

    @Transactional
    public long open(NewOrder input, Actor actor) {
        long id = db.sql("""
                INSERT INTO orders(vehicle_id, mileage, complaint, stage)
                SELECT id, ?, ?, 'ABERTA' FROM vehicles WHERE id = ? RETURNING id
                """).params(input.mileage(), input.complaint().strip(), input.vehicleId())
                .query(Long.class).optional().orElseThrow(ApiProblem::missing);
        history(id, Stage.ABERTA, "Ordem aberta na recepção.", actor);
        return id;
    }

    @Transactional
    public int saveDraft(long id, Draft input, Actor actor) {
        OrderLock order = lock(id, actor);
        requireStage(order, Stage.ABERTA, Stage.EM_ORCAMENTO, Stage.AGUARDANDO_APROVACAO, Stage.APROVADA,
                Stage.RECUSADA, Stage.EM_EXECUCAO);
        boolean replacingSent = order.currentVersion() != null && order.stage() != Stage.EM_ORCAMENTO;
        if (!Objects.equals(order.currentVersion(), input.expectedVersion()) || replacingSent != input.replaceSentVersion()) {
            throw stale();
        }

        List<QuoteItem> items = prepareItems(id, input.items());
        int version;
        if (order.stage() == Stage.EM_ORCAMENTO) {
            version = order.currentVersion();
            int updated = db.sql("""
                    UPDATE quotes SET revision = revision + 1
                    WHERE order_id = ? AND version = ? AND revision = ? AND sent_at IS NULL
                    """).params(id, version, input.expectedRevision()).update();
            if (updated == 0) {
                throw stale();
            }
            db.sql("DELETE FROM quote_items WHERE order_id = ? AND version = ?").params(id, version).update();
        } else {
            version = order.currentVersion() == null ? 1 : order.currentVersion() + 1;
            db.sql("INSERT INTO quotes(order_id, version) VALUES (?, ?)").params(id, version).update();
            db.sql("UPDATE orders SET stage = 'EM_ORCAMENTO', current_version = ? WHERE id = ?")
                    .params(version, id).update();
            history(id, Stage.EM_ORCAMENTO, "Orçamento v" + version + " criado.", actor);
        }
        for (QuoteItem item : items) {
            db.sql("""
                    INSERT INTO quote_items(order_id, version, part_id, description, quantity, unit_price)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """).params(id, version, item.partId(), item.description(), item.quantity(), item.unitPrice()).update();
        }
        return version;
    }

    private List<QuoteItem> prepareItems(long id, List<DraftLine> lines) {
        List<QuoteItem> items = new ArrayList<>();
        Map<Long, Integer> quantities = new HashMap<>();
        for (DraftLine line : lines) {
            String description;
            if (line.partId() == null) {
                if (line.description() == null || line.description().isBlank()) {
                    throw badRequest("Informe a descrição da mão de obra.");
                }
                description = line.description().strip();
            } else {
                if (quantities.putIfAbsent(line.partId(), line.quantity()) != null) {
                    throw badRequest("Use uma linha por peça no orçamento.");
                }
                description = registry.part(line.partId()).name();
            }
            items.add(new QuoteItem(line.partId(), description, line.quantity(), line.unitPrice()));
        }
        record Consumed(long partId, long quantity) {}
        List<Consumed> consumed = db.sql("SELECT part_id, SUM(quantity) AS quantity FROM part_usage WHERE order_id = ? GROUP BY part_id")
                .param(id).query(Consumed.class).list();
        for (Consumed usage : consumed) {
            if (quantities.getOrDefault(usage.partId(), 0) < usage.quantity()) {
                throw conflict("A nova versão deve incluir as quantidades das peças já usadas.");
            }
        }
        return items;
    }

    @Transactional
    public void send(long id, int version, int revision, Actor actor) {
        OrderLock order = lock(id, actor);
        requireVersion(order, version);
        requireStage(order, Stage.EM_ORCAMENTO);
        int updated = db.sql("""
                UPDATE quotes SET sent_at = now()
                WHERE order_id = ? AND version = ? AND revision = ? AND sent_at IS NULL
                """).params(id, version, revision).update();
        if (updated == 0) {
            throw stale();
        }
        move(id, Stage.AGUARDANDO_APROVACAO, "Orçamento v" + version + " enviado ao portal.", actor);
    }

    @Transactional
    public void decide(long id, int version, Decision decision, Actor actor) {
        OrderLock order = lock(id, actor);
        requireVersion(order, version);
        requireStage(order, Stage.AGUARDANDO_APROVACAO);
        db.sql("UPDATE quotes SET decision = ?, decided_at = now(), decided_by = ? WHERE order_id = ? AND version = ?")
                .params(decision.name(), actor.id(), id, version).update();
        Stage stage = decision == Decision.APROVADA ? Stage.APROVADA : Stage.RECUSADA;
        String result = decision == Decision.APROVADA ? " aprovado." : " recusado.";
        move(id, stage, "Orçamento v" + version + result, actor);
    }

    @Transactional
    public void transition(long id, Action action, Actor actor) {
        OrderLock order = lock(id, actor);
        switch (action) {
            case INICIAR -> {
                requireStage(order, Stage.APROVADA);
                move(id, Stage.EM_EXECUCAO, "Execução iniciada.", actor);
            }
            case CONCLUIR -> {
                requireStage(order, Stage.EM_EXECUCAO);
                move(id, Stage.CONCLUIDA, "Serviços concluídos.", actor);
            }
            case ENTREGAR -> {
                requireStage(order, Stage.CONCLUIDA);
                move(id, Stage.ENTREGUE, "Entrega do veículo registrada.", actor);
            }
        }
    }

    @Transactional
    public void recordService(long id, String description, Actor actor) {
        OrderLock order = lock(id, actor);
        requireStage(order, Stage.EM_EXECUCAO);
        db.sql("INSERT INTO services_performed(order_id, version, description, actor_id) VALUES (?, ?, ?, ?)")
                .params(id, order.currentVersion(), description.strip(), actor.id()).update();
    }

    @Transactional
    public void consume(long id, Consume input, Actor actor) {
        OrderLock order = lock(id, actor);
        requireStage(order, Stage.EM_EXECUCAO);
        int approved = db.sql("SELECT quantity FROM quote_items WHERE order_id = ? AND version = ? AND part_id = ?")
                .params(id, order.currentVersion(), input.partId()).query(Integer.class).optional().orElse(0);
        long used = db.sql("SELECT COALESCE(SUM(quantity), 0) FROM part_usage WHERE order_id = ? AND part_id = ?")
                .params(id, input.partId()).query(Long.class).single();
        if (used + input.quantity() > approved) {
            throw conflict("A quantidade supera o saldo aprovado para esta peça.");
        }
        int updated = db.sql("UPDATE parts SET stock = stock - ? WHERE id = ? AND stock >= ?")
                .params(input.quantity(), input.partId(), input.quantity()).update();
        if (updated == 0) {
            throw conflict("Estoque insuficiente para registrar o uso.");
        }
        db.sql("INSERT INTO part_usage(order_id, version, part_id, quantity, actor_id) VALUES (?, ?, ?, ?, ?)")
                .params(id, order.currentVersion(), input.partId(), input.quantity(), actor.id()).update();
    }

    private OrderLock lock(long id, Actor actor) {
        return db.sql("""
                SELECT o.id, v.customer_id, o.stage, o.current_version
                FROM orders o JOIN vehicles v ON v.id = o.vehicle_id
                WHERE o.id = ? AND (CAST(? AS bigint) IS NULL OR v.customer_id = ?)
                FOR UPDATE OF o
                """).params(id, actor.customerId(), actor.customerId()).query(OrderLock.class)
                .optional().orElseThrow(ApiProblem::missing);
    }

    private void checkOwner(long customerId, Actor actor) {
        if (actor.role() == Role.CLIENTE && !Objects.equals(actor.customerId(), customerId)) {
            throw missing();
        }
    }

    private void requireVersion(OrderLock order, int version) {
        if (!Objects.equals(order.currentVersion(), version)) {
            throw stale();
        }
    }

    private ResponseStatusException stale() {
        return conflict("O orçamento foi atualizado. Recarregue a ordem para consultar a versão vigente.");
    }

    private void requireStage(OrderLock order, Stage... stages) {
        for (Stage stage : stages) {
            if (order.stage() == stage) {
                return;
            }
        }
        throw conflict("A ação não está disponível na etapa atual da ordem.");
    }

    private void move(long id, Stage stage, String note, Actor actor) {
        db.sql("UPDATE orders SET stage = ? WHERE id = ?").params(stage.name(), id).update();
        history(id, stage, note, actor);
    }

    private void history(long id, Stage stage, String note, Actor actor) {
        db.sql("INSERT INTO order_history(order_id, stage, note, actor_id) VALUES (?, ?, ?, ?)")
                .params(id, stage.name(), note, actor.id()).update();
    }
}
