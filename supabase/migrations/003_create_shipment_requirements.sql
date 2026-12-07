BEGIN;

CREATE TABLE IF NOT EXISTS public.shipment_requirements (
    shipment_reference TEXT PRIMARY KEY
        CHECK (
            shipment_reference <> ''
            AND shipment_reference = btrim(shipment_reference)
        ),
    expected_types TEXT[] NOT NULL
        CHECK (cardinality(expected_types) > 0)
);

ALTER TABLE public.shipment_requirements ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.shipment_requirements
    FROM PUBLIC, anon, authenticated, service_role;

GRANT SELECT, INSERT, UPDATE ON public.shipment_requirements
    TO service_role;

NOTIFY pgrst, 'reload schema';

COMMIT;
