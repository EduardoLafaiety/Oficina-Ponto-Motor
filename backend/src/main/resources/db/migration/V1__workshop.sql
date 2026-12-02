CREATE TABLE customers (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name varchar(120) NOT NULL,
    phone varchar(30) NOT NULL
);

CREATE TABLE accounts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email varchar(160) NOT NULL UNIQUE,
    password_hash varchar(100) NOT NULL,
    role varchar(12) NOT NULL CHECK (role IN ('ATENDENTE', 'MECANICO', 'CLIENTE')),
    name varchar(120) NOT NULL,
    customer_id bigint UNIQUE REFERENCES customers(id),
    CHECK ((role = 'CLIENTE') = (customer_id IS NOT NULL))
);

CREATE TABLE vehicles (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES customers(id),
    plate varchar(7) NOT NULL UNIQUE,
    model varchar(100) NOT NULL,
    model_year int NOT NULL CHECK (model_year BETWEEN 1900 AND 2100)
);

CREATE TABLE parts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku varchar(32) NOT NULL UNIQUE,
    name varchar(120) NOT NULL,
    unit_price numeric(12,2) NOT NULL CHECK (unit_price >= 0),
    stock int NOT NULL CHECK (stock >= 0)
);

CREATE TABLE orders (
    id bigint GENERATED ALWAYS AS IDENTITY (START WITH 1041) PRIMARY KEY,
    vehicle_id bigint NOT NULL REFERENCES vehicles(id),
    mileage int NOT NULL CHECK (mileage >= 0),
    complaint varchar(2000) NOT NULL,
    stage varchar(28) NOT NULL CHECK (stage IN (
        'ABERTA', 'EM_ORCAMENTO', 'AGUARDANDO_APROVACAO', 'APROVADA',
        'RECUSADA', 'EM_EXECUCAO', 'CONCLUIDA', 'ENTREGUE'
    )),
    current_version int,
    opened_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE quotes (
    order_id bigint NOT NULL REFERENCES orders(id),
    version int NOT NULL CHECK (version > 0),
    revision int NOT NULL DEFAULT 1 CHECK (revision > 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    sent_at timestamptz,
    decision varchar(10) CHECK (decision IN ('APROVADA', 'RECUSADA')),
    decided_at timestamptz,
    decided_by bigint REFERENCES accounts(id),
    PRIMARY KEY (order_id, version),
    CHECK ((decision IS NULL AND decided_at IS NULL AND decided_by IS NULL)
        OR (decision IS NOT NULL AND sent_at IS NOT NULL AND decided_at IS NOT NULL AND decided_by IS NOT NULL))
);

ALTER TABLE orders ADD FOREIGN KEY (id, current_version) REFERENCES quotes(order_id, version);

CREATE TABLE quote_items (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL,
    version int NOT NULL,
    part_id bigint REFERENCES parts(id),
    description varchar(160) NOT NULL,
    quantity int NOT NULL CHECK (quantity > 0),
    unit_price numeric(12,2) NOT NULL CHECK (unit_price >= 0),
    FOREIGN KEY (order_id, version) REFERENCES quotes(order_id, version)
);

CREATE UNIQUE INDEX quote_unique_part ON quote_items(order_id, version, part_id) WHERE part_id IS NOT NULL;

CREATE TABLE order_history (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders(id),
    stage varchar(28) NOT NULL,
    note varchar(200) NOT NULL,
    actor_id bigint NOT NULL REFERENCES accounts(id),
    occurred_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE services_performed (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL,
    version int NOT NULL,
    description varchar(1000) NOT NULL,
    actor_id bigint NOT NULL REFERENCES accounts(id),
    occurred_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (order_id, version) REFERENCES quotes(order_id, version)
);

CREATE TABLE part_usage (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL,
    version int NOT NULL,
    part_id bigint NOT NULL REFERENCES parts(id),
    quantity int NOT NULL CHECK (quantity > 0),
    actor_id bigint NOT NULL REFERENCES accounts(id),
    occurred_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (order_id, version) REFERENCES quotes(order_id, version)
);

CREATE INDEX vehicles_by_customer ON vehicles(customer_id);
CREATE INDEX orders_by_vehicle ON orders(vehicle_id);
CREATE INDEX quote_items_by_version ON quote_items(order_id, version);
CREATE INDEX history_by_order ON order_history(order_id, id);
CREATE INDEX services_by_order ON services_performed(order_id, id);
CREATE INDEX usage_by_order_part ON part_usage(order_id, part_id);
