-- Source OLTP database for Pertemuan 6.
-- The app writes into these tables; the pipeline only reads them.
DROP SCHEMA IF EXISTS supply_app CASCADE;
CREATE SCHEMA supply_app;

CREATE TABLE supply_app.facilities (
    facility_id      INT PRIMARY KEY,
    facility_code    TEXT NOT NULL UNIQUE,
    facility_name    TEXT NOT NULL,
    facility_type_id SMALLINT NOT NULL,
    province_id      INT,
    regency_id       INT,
    is_supplier      SMALLINT NOT NULL DEFAULT 0,
    created_at       TIMESTAMP NOT NULL,
    updated_at       TIMESTAMP NOT NULL
);

CREATE TABLE supply_app.products (
    product_id      INT PRIMARY KEY,
    product_code    TEXT NOT NULL UNIQUE,
    product_name    TEXT NOT NULL,
    product_type_id SMALLINT NOT NULL,
    is_cold_chain   SMALLINT NOT NULL DEFAULT 0,
    min_temp_c      NUMERIC(5,2),
    max_temp_c      NUMERIC(5,2),
    created_at      TIMESTAMP NOT NULL,
    updated_at      TIMESTAMP NOT NULL
);

CREATE TABLE supply_app.inventory (
    inventory_id  INT PRIMARY KEY,
    facility_id   INT NOT NULL REFERENCES supply_app.facilities (facility_id),
    program_id    SMALLINT NOT NULL,
    product_id    INT NOT NULL REFERENCES supply_app.products (product_id),
    lot_id        INT,
    qty_available BIGINT NOT NULL DEFAULT 0,
    created_at    TIMESTAMP NOT NULL,
    updated_at    TIMESTAMP NOT NULL
);

CREATE TABLE supply_app.requests (
    request_id     INT PRIMARY KEY,
    request_number TEXT NOT NULL,
    requester_id   INT NOT NULL REFERENCES supply_app.facilities (facility_id),
    supplier_id    INT NOT NULL REFERENCES supply_app.facilities (facility_id),
    program_id     SMALLINT NOT NULL,
    status_id      SMALLINT NOT NULL,
    total_lines    INT NOT NULL DEFAULT 0,
    created_at     TIMESTAMP NOT NULL,
    approved_at    TIMESTAMP,
    shipped_at     TIMESTAMP,
    received_at    TIMESTAMP,
    updated_at     TIMESTAMP NOT NULL,
    deleted_at     TIMESTAMP
);

CREATE TABLE supply_app.request_lines (
    line_id       INT PRIMARY KEY,
    request_id    INT NOT NULL REFERENCES supply_app.requests (request_id),
    product_id    INT NOT NULL REFERENCES supply_app.products (product_id),
    qty_requested BIGINT NOT NULL,
    qty_approved  BIGINT,
    qty_shipped   BIGINT,
    created_at    TIMESTAMP NOT NULL,
    updated_at    TIMESTAMP NOT NULL
);
