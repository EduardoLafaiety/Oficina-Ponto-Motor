package br.com.oficina;

import static br.com.oficina.ApiProblem.*;
import static br.com.oficina.Models.*;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

@Service
class Registry {
    private final JdbcClient db;
    private final PasswordEncoder passwords;

    Registry(JdbcClient db, PasswordEncoder passwords) {
        this.db = db;
        this.passwords = passwords;
    }

    record Login(String email, String passwordHash, Role role) {}

    Optional<Login> login(String email) {
        return db.sql("SELECT email, password_hash, role FROM accounts WHERE email = ?")
                .param(email).query(Login.class).optional();
    }

    Actor actor(String email) {
        return db.sql("SELECT id, name, email, role, customer_id FROM accounts WHERE email = ?")
                .param(email).query(Actor.class).optional().orElseThrow(ApiProblem::missing);
    }

    @Transactional
    public Customer addCustomer(NewCustomer input) {
        String name = input.name().strip();
        String email = input.email().strip().toLowerCase(Locale.ROOT);
        String hash = passwordHash(input.password());
        long id = db.sql("INSERT INTO customers(name, phone) VALUES (?, ?) RETURNING id")
                .params(name, input.phone().strip()).query(Long.class).single();
        db.sql("INSERT INTO accounts(email, password_hash, role, name, customer_id) VALUES (?, ?, 'CLIENTE', ?, ?)")
                .params(email, hash, name, id).update();
        return new Customer(id, name, email, input.phone().strip());
    }

    void ensureStaff(String name, String email, String password, Role role) {
        if (email.isBlank() && password.isBlank()) {
            return;
        }
        if (email.isBlank() || password.isBlank()) {
            throw new IllegalStateException("Informe o e-mail e a senha inicial do perfil " + role);
        }
        db.sql("""
                INSERT INTO accounts(email, password_hash, role, name) VALUES (?, ?, ?, ?)
                ON CONFLICT (email) DO NOTHING
                """).params(email.strip().toLowerCase(Locale.ROOT), passwordHash(password), role.name(), name).update();
    }

    private String passwordHash(String password) {
        if (password.length() < 8 || password.getBytes(StandardCharsets.UTF_8).length > 72) {
            throw badRequest("A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes.");
        }
        return passwords.encode(password);
    }

    List<Customer> customers() {
        return db.sql("""
                SELECT c.id, c.name, a.email, c.phone FROM customers c
                JOIN accounts a ON a.customer_id = c.id ORDER BY c.name, c.id
                """).query(Customer.class).list();
    }

    List<Vehicle> vehicles(long customerId) {
        return db.sql("SELECT * FROM vehicles WHERE customer_id = ? ORDER BY model, plate")
                .param(customerId).query(Vehicle.class).list();
    }

    Vehicle addVehicle(NewVehicle input) {
        String plate = input.plate().strip().toUpperCase(Locale.ROOT).replace("-", "");
        if (!plate.matches("[A-Z]{3}[0-9][A-Z0-9][0-9]{2}")) {
            throw badRequest("Informe uma placa no formato ABC1234 ou ABC1D23.");
        }
        return db.sql("""
                INSERT INTO vehicles(customer_id, plate, model, model_year)
                SELECT id, ?, ?, ? FROM customers WHERE id = ? RETURNING *
                """).params(plate, input.model().strip(), input.modelYear(), input.customerId())
                .query(Vehicle.class).optional().orElseThrow(ApiProblem::missing);
    }

    List<Part> parts() {
        return db.sql("SELECT * FROM parts ORDER BY name, sku").query(Part.class).list();
    }

    Part part(long id) {
        return db.sql("SELECT * FROM parts WHERE id = ?").param(id)
                .query(Part.class).optional().orElseThrow(ApiProblem::missing);
    }

    Part addPart(NewPart input) {
        return db.sql("INSERT INTO parts(sku, name, unit_price, stock) VALUES (?, ?, ?, ?) RETURNING *")
                .params(input.sku().strip().toUpperCase(Locale.ROOT), input.name().strip(), input.unitPrice(), input.stock())
                .query(Part.class).single();
    }

    Part restock(long id, int quantity) {
        return db.sql("UPDATE parts SET stock = stock + ? WHERE id = ? AND stock <= 2147483647 - ? RETURNING *")
                .params(quantity, id, quantity).query(Part.class).optional().orElseGet(() -> {
                    part(id);
                    throw conflict("A reposição ultrapassa o limite de estoque.");
                });
    }
}
