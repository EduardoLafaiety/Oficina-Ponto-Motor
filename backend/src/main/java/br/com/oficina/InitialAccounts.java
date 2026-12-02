package br.com.oficina;

import static br.com.oficina.Models.Role.*;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;

@Component
class InitialAccounts implements ApplicationRunner {
    private final Registry registry;

    @Value("${workshop.staff-email}")
    private String staffEmail;
    @Value("${workshop.staff-password}")
    private String staffPassword;
    @Value("${workshop.mechanic-email}")
    private String mechanicEmail;
    @Value("${workshop.mechanic-password}")
    private String mechanicPassword;

    InitialAccounts(Registry registry) {
        this.registry = registry;
    }

    @Override
    public void run(ApplicationArguments args) {
        registry.ensureStaff("Atendimento", staffEmail, staffPassword, ATENDENTE);
        registry.ensureStaff("Mecânica", mechanicEmail, mechanicPassword, MECANICO);
    }
}
