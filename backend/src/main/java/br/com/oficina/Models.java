package br.com.oficina;

import com.fasterxml.jackson.annotation.JsonFormat;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;

final class Models {
    private Models() {}

    enum Role { ATENDENTE, MECANICO, CLIENTE }
    enum Stage {
        ABERTA, EM_ORCAMENTO, AGUARDANDO_APROVACAO, APROVADA, RECUSADA, EM_EXECUCAO, CONCLUIDA, ENTREGUE
    }
    enum Decision { APROVADA, RECUSADA }
    enum Action { INICIAR, CONCLUIR, ENTREGAR }

    record Actor(long id, String name, String email, Role role, Long customerId) {}
    record Customer(long id, String name, String email, String phone) {}
    record Vehicle(long id, long customerId, String plate, String model, int modelYear) {}
    record Part(long id, String sku, String name, @JsonFormat(shape = JsonFormat.Shape.STRING) BigDecimal unitPrice, int stock) {}
    record OrderRow(long id, long vehicleId, long customerId, String customer, String plate, String model,
                    int modelYear, int mileage, String complaint, Stage stage, Integer currentVersion,
                    OffsetDateTime openedAt) {}
    record OrderLock(long id, long customerId, Stage stage, Integer currentVersion) {}
    record History(Stage stage, String note, String actor, OffsetDateTime occurredAt) {}
    record Performed(String description, int version, String actor, OffsetDateTime occurredAt) {}
    record Usage(long partId, String partName, int quantity, int version, String actor, OffsetDateTime occurredAt) {}
    record QuoteHeader(int version, int revision, OffsetDateTime createdAt, OffsetDateTime sentAt, Decision decision,
                       OffsetDateTime decidedAt, String approver) {}
    record QuoteItem(Long partId, String description, int quantity,
                     @JsonFormat(shape = JsonFormat.Shape.STRING) BigDecimal unitPrice) {
        @JsonFormat(shape = JsonFormat.Shape.STRING)
        public BigDecimal getTotal() {
            return unitPrice.multiply(BigDecimal.valueOf(quantity));
        }
    }
    record Quote(int version, int revision, OffsetDateTime createdAt, OffsetDateTime sentAt, Decision decision,
                 OffsetDateTime decidedAt, String approver, boolean current, List<QuoteItem> items,
                 @JsonFormat(shape = JsonFormat.Shape.STRING) BigDecimal partsTotal,
                 @JsonFormat(shape = JsonFormat.Shape.STRING) BigDecimal laborTotal,
                 @JsonFormat(shape = JsonFormat.Shape.STRING) BigDecimal total) {}
    record Detail(OrderRow order, List<Quote> quotes, List<History> history, List<Performed> services, List<Usage> usage) {}

    record NewCustomer(@NotBlank @Size(max = 120) String name,
                       @NotBlank @Email @Size(max = 160) String email,
                       @NotBlank @Size(max = 30) String phone,
                       @NotBlank @Size(min = 8, max = 72) String password) {}
    record NewVehicle(@NotNull @Positive Long customerId, @NotBlank @Size(max = 12) String plate,
                      @NotBlank @Size(max = 100) String model, @NotNull @Min(1900) @Max(2100) Integer modelYear) {}
    record NewOrder(@NotNull @Positive Long vehicleId, @NotNull @PositiveOrZero Integer mileage,
                    @NotBlank @Size(max = 2000) String complaint) {}
    record NewPart(@NotBlank @Size(max = 32) String sku, @NotBlank @Size(max = 120) String name,
                   @NotNull @PositiveOrZero @Digits(integer = 10, fraction = 2) BigDecimal unitPrice,
                   @NotNull @PositiveOrZero Integer stock) {}
    record Restock(@NotNull @Positive @Max(1000000) Integer quantity) {}
    record DraftLine(@Positive Long partId, @Size(max = 160) String description,
                     @NotNull @Positive @Max(1000000) Integer quantity,
                     @NotNull @PositiveOrZero @Digits(integer = 10, fraction = 2) BigDecimal unitPrice) {}
    record Draft(@Positive Integer expectedVersion, @Positive Integer expectedRevision, boolean replaceSentVersion,
                 @NotEmpty @Size(max = 100) List<@NotNull @Valid DraftLine> items) {}
    record SendQuote(@NotNull @Positive Integer revision) {}
    record QuoteDecision(@NotNull Decision decision) {}
    record OrderAction(@NotNull Action action) {}
    record NewService(@NotBlank @Size(max = 1000) String description) {}
    record Consume(@NotNull @Positive Long partId, @NotNull @Positive @Max(1000000) Integer quantity) {}
}
