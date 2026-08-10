CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE locations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE compartments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    location_id uuid NOT NULL REFERENCES locations(id),
    size text NOT NULL CHECK (size IN ('small', 'medium', 'large')),
    status text NOT NULL DEFAULT 'available'
        CHECK (status IN ('available', 'reserved', 'open', 'occupied', 'out_of_service')),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX compartments_availability_idx
    ON compartments (location_id, size, status);

INSERT INTO locations (id, name)
VALUES ('11111111-1111-1111-1111-111111111111', 'Central Market');

INSERT INTO compartments (location_id, size)
VALUES
    ('11111111-1111-1111-1111-111111111111', 'small'),
    ('11111111-1111-1111-1111-111111111111', 'medium'),
    ('11111111-1111-1111-1111-111111111111', 'medium'),
    ('11111111-1111-1111-1111-111111111111', 'large');
