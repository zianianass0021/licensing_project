-- Schéma SQL V1 (PostgreSQL)

-- Table des éditeurs/fournisseurs de logiciels.
CREATE TABLE publishers (
    id UUID PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Produits publiés par un éditeur.
CREATE TABLE products (
    id UUID PRIMARY KEY,
    publisher_id UUID NOT NULL REFERENCES publishers(id),
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Clients finaux (entreprises/utilisateurs) possédant des licences.
CREATE TABLE customers (
    id UUID PRIMARY KEY,
    external_ref VARCHAR(128) UNIQUE,
    email VARCHAR(255),
    company_name VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Types ENUM PostgreSQL pour sécuriser les valeurs métier autorisées.
CREATE TYPE license_plan AS ENUM ('PERPETUAL', 'SUBSCRIPTION');
CREATE TYPE license_status AS ENUM ('ACTIVE', 'EXPIRED', 'SUSPENDED', 'REVOKED');

-- Table principale des licences.
CREATE TABLE licenses (
    id UUID PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    customer_id UUID NOT NULL REFERENCES customers(id),
    license_key_hash VARCHAR(128) NOT NULL UNIQUE,
    plan license_plan NOT NULL,
    status license_status NOT NULL DEFAULT 'ACTIVE',
    seats INTEGER NOT NULL DEFAULT 1,
    max_activations INTEGER NOT NULL DEFAULT 1,
    starts_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ,
    grace_period_hours INTEGER NOT NULL DEFAULT 72,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Statut d'activation machine.
CREATE TYPE activation_status AS ENUM ('ACTIVE', 'DEACTIVATED', 'BLOCKED');

-- Activations par machine (1 licence peut avoir plusieurs activations selon quota).
CREATE TABLE machine_activations (
    id UUID PRIMARY KEY,
    license_id UUID NOT NULL REFERENCES licenses(id),
    machine_fingerprint_hash VARCHAR(128) NOT NULL,
    machine_label VARCHAR(120),
    status activation_status NOT NULL DEFAULT 'ACTIVE',
    first_activated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_validated_at TIMESTAMPTZ,
    validation_token_jti VARCHAR(128),
    app_version VARCHAR(64),
    os_name VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (license_id, machine_fingerprint_hash)
);

-- Types d'événements d'audit.
CREATE TYPE event_type AS ENUM (
    'LICENSE_CREATED',
    'LICENSE_REVOKED',
    'ACTIVATION_SUCCESS',
    'ACTIVATION_DENIED',
    'VALIDATION_OK',
    'VALIDATION_DENIED'
);

-- Journal d'événements (traçabilité).
CREATE TABLE license_events (
    id UUID PRIMARY KEY,
    license_id UUID REFERENCES licenses(id),
    activation_id UUID REFERENCES machine_activations(id),
    event_type event_type NOT NULL,
    reason_code VARCHAR(64),
    source_ip INET,
    payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index de performance pour les requêtes fréquentes.
CREATE INDEX idx_licenses_product_status ON licenses(product_id, status);
CREATE INDEX idx_licenses_customer ON licenses(customer_id);
CREATE INDEX idx_activations_license_status ON machine_activations(license_id, status);
CREATE INDEX idx_events_license_created_at ON license_events(license_id, created_at DESC);
