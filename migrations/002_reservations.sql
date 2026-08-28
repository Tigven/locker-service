CREATE TABLE reservations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    partner_order_id text NOT NULL,
    compartment_id uuid NOT NULL REFERENCES compartments(id),
    expires_at timestamptz NOT NULL,
    courier_code text NOT NULL,
    status text NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'cancelled', 'completed')),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX reservations_partner_order_idx
    ON reservations (partner_order_id);
