package br.com.oficina;

import static br.com.oficina.Models.*;

import jakarta.validation.Valid;
import java.security.Principal;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
class Api {
    private final Registry registry;
    private final Workshop workshop;

    Api(Registry registry, Workshop workshop) {
        this.registry = registry;
        this.workshop = workshop;
    }

    @GetMapping("/csrf")
    Map<String, String> csrf(CsrfToken token) {
        return Map.of("headerName", token.getHeaderName(), "token", token.getToken());
    }

    @GetMapping("/me")
    Actor me(Principal principal) {
        return registry.actor(principal.getName());
    }

    @GetMapping("/orders")
    List<OrderRow> orders(@RequestParam(required = false) Stage stage, Principal principal) {
        return workshop.orders(me(principal), stage);
    }

    @GetMapping("/orders/{id}")
    Detail detail(@PathVariable long id, Principal principal) {
        return workshop.detail(id, me(principal));
    }

    @GetMapping("/customers")
    @PreAuthorize("hasRole('ATENDENTE')")
    List<Customer> customers() {
        return registry.customers();
    }

    @PostMapping("/customers")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasRole('ATENDENTE')")
    Customer createCustomer(@Valid @RequestBody NewCustomer input) {
        return registry.addCustomer(input);
    }

    @GetMapping("/customers/{id}/vehicles")
    @PreAuthorize("hasRole('ATENDENTE')")
    List<Vehicle> vehicles(@PathVariable long id) {
        return registry.vehicles(id);
    }

    @PostMapping("/vehicles")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasRole('ATENDENTE')")
    Vehicle createVehicle(@Valid @RequestBody NewVehicle input) {
        return registry.addVehicle(input);
    }

    @PostMapping("/orders")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasRole('ATENDENTE')")
    Map<String, Long> open(@Valid @RequestBody NewOrder input, Principal principal) {
        return Map.of("id", workshop.open(input, me(principal)));
    }

    @GetMapping("/parts")
    @PreAuthorize("hasAnyRole('ATENDENTE', 'MECANICO')")
    List<Part> parts() {
        return registry.parts();
    }

    @PostMapping("/parts")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasRole('ATENDENTE')")
    Part createPart(@Valid @RequestBody NewPart input) {
        return registry.addPart(input);
    }

    @PostMapping("/parts/{id}/restock")
    @PreAuthorize("hasRole('ATENDENTE')")
    Part restock(@PathVariable long id, @Valid @RequestBody Restock input) {
        return registry.restock(id, input.quantity());
    }

    @PutMapping("/orders/{id}/draft")
    @PreAuthorize("hasRole('ATENDENTE')")
    Map<String, Integer> draft(@PathVariable long id, @Valid @RequestBody Draft input, Principal principal) {
        return Map.of("version", workshop.saveDraft(id, input, me(principal)));
    }

    @PostMapping("/orders/{id}/quotes/{version}/send")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @PreAuthorize("hasRole('ATENDENTE')")
    void send(@PathVariable long id, @PathVariable int version, @Valid @RequestBody SendQuote input, Principal principal) {
        workshop.send(id, version, input.revision(), me(principal));
    }

    @PostMapping("/orders/{id}/quotes/{version}/decision")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @PreAuthorize("hasRole('CLIENTE')")
    void decide(@PathVariable long id, @PathVariable int version, @Valid @RequestBody QuoteDecision input, Principal principal) {
        workshop.decide(id, version, input.decision(), me(principal));
    }

    @PostMapping("/orders/{id}/actions")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @PreAuthorize("(#input.action().name() == 'ENTREGAR' and hasRole('ATENDENTE')) or "
            + "(#input.action().name() != 'ENTREGAR' and hasRole('MECANICO'))")
    void transition(@PathVariable long id, @Valid @RequestBody OrderAction input, Principal principal) {
        workshop.transition(id, input.action(), me(principal));
    }

    @PostMapping("/orders/{id}/services")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @PreAuthorize("hasRole('MECANICO')")
    void service(@PathVariable long id, @Valid @RequestBody NewService input, Principal principal) {
        workshop.recordService(id, input.description(), me(principal));
    }

    @PostMapping("/orders/{id}/usage")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @PreAuthorize("hasRole('MECANICO')")
    void consume(@PathVariable long id, @Valid @RequestBody Consume input, Principal principal) {
        workshop.consume(id, input, me(principal));
    }
}
