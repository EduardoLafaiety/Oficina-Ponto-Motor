package br.com.oficina;

import static br.com.oficina.Models.*;

import java.math.BigDecimal;
import java.util.List;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
@Profile("dev")
class DemoData implements ApplicationRunner {
    private static final String PASSWORD = "Oficina123!";
    private final Registry registry;
    private final Workshop workshop;

    DemoData(Registry registry, Workshop workshop) {
        this.registry = registry;
        this.workshop = workshop;
    }

    @Override
    @Transactional
    public void run(ApplicationArguments args) {
        if (registry.login("cliente@oficina.test").isPresent()) {
            return;
        }
        registry.ensureStaff("Marina Costa", "atendente@oficina.test", PASSWORD, Role.ATENDENTE);
        registry.ensureStaff("Rafael Lima", "mecanico@oficina.test", PASSWORD, Role.MECANICO);
        Actor attendant = registry.actor("atendente@oficina.test");
        Actor mechanic = registry.actor("mecanico@oficina.test");

        Customer ana = registry.addCustomer(new NewCustomer("Ana Ribeiro", "cliente@oficina.test", "11 99915-2020", PASSWORD));
        Customer diego = registry.addCustomer(new NewCustomer("Diego Almeida", "diego@oficina.test", "11 98840-7400", PASSWORD));
        Customer carla = registry.addCustomer(new NewCustomer("Carla Mendes", "carla@oficina.test", "11 99710-8040", PASSWORD));

        Part pad = registry.addPart(new NewPart("FRE-014", "Jogo de pastilhas dianteiras", new BigDecimal("189.90"), 12));
        Part oil = registry.addPart(new NewPart("LUB-030", "Óleo 5W30 sintético (1 L)", new BigDecimal("49.90"), 24));
        Part filter = registry.addPart(new NewPart("FIL-006", "Filtro de óleo", new BigDecimal("34.90"), 8));
        Part plug = registry.addPart(new NewPart("IGN-022", "Vela de ignição", new BigDecimal("39.50"), 2));
        registry.addPart(new NewPart("AR-018", "Filtro de ar do motor", new BigDecimal("52.00"), 6));

        long delivered = open(diego, attendant, "GHT2C30", "Toyota Corolla", 2021, 51800, "Revisão periódica de óleo e filtro.");
        approve(delivered, attendant, diego, List.of(part(oil, 4), part(filter, 1), labor("Revisão e troca de óleo", "140.00")));
        workshop.transition(delivered, Action.INICIAR, mechanic);
        workshop.recordService(delivered, "Óleo e filtro substituídos. Nível conferido.", mechanic);
        workshop.consume(delivered, new Consume(oil.id(), 4), mechanic);
        workshop.consume(delivered, new Consume(filter.id(), 1), mechanic);
        workshop.transition(delivered, Action.CONCLUIR, mechanic);
        workshop.transition(delivered, Action.ENTREGAR, attendant);

        long executing = open(carla, attendant, "MEC7E52", "Jeep Renegade", 2020, 73000, "Motor falha ao acelerar.");
        approve(executing, attendant, carla, List.of(part(plug, 4), labor("Diagnóstico da ignição", "160.00")));
        workshop.transition(executing, Action.INICIAR, mechanic);
        workshop.recordService(executing, "Falhas identificadas no conjunto de ignição.", mechanic);

        long waiting = open(diego, attendant, "DXP4K82", "Hyundai HB20", 2023, 32600, "Luz de revisão acesa no painel.");
        quote(waiting, attendant, List.of(part(filter, 1), labor("Inspeção e revisão", "180.00")));

        long draft = open(carla, attendant, "RTA9B21", "Fiat Argo", 2022, 40720, "Ruído ao passar em desníveis.");
        workshop.saveDraft(draft, new Draft(null, null, false, List.of(labor("Inspeção da suspensão", "110.00"))), attendant);

        long pending = open(ana, attendant, "BRA2E19", "Volkswagen Polo", 2021, 64250, "Ruído metálico ao frear e pedal vibrando.");
        quote(pending, attendant, List.of(part(pad, 1), labor("Substituição de pastilhas dianteiras", "150.00")));

        open(ana, attendant, "PLA1123", "Honda Fit", 2017, 91025, "Verificar ar-condicionado com baixa refrigeração.");
    }

    private long open(Customer customer, Actor attendant, String plate, String model, int year, int mileage, String complaint) {
        Vehicle vehicle = registry.addVehicle(new NewVehicle(customer.id(), plate, model, year));
        return workshop.open(new NewOrder(vehicle.id(), mileage, complaint), attendant);
    }

    private void quote(long id, Actor attendant, List<DraftLine> lines) {
        int version = workshop.saveDraft(id, new Draft(null, null, false, lines), attendant);
        workshop.send(id, version, 1, attendant);
    }

    private void approve(long id, Actor attendant, Customer customer, List<DraftLine> lines) {
        quote(id, attendant, lines);
        workshop.decide(id, 1, Decision.APROVADA, registry.actor(customer.email()));
    }

    private DraftLine part(Part part, int quantity) {
        return new DraftLine(part.id(), null, quantity, part.unitPrice());
    }

    private DraftLine labor(String description, String price) {
        return new DraftLine(null, description, 1, new BigDecimal(price));
    }
}
