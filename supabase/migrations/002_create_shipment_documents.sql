BEGIN;

CREATE TABLE public.shipment_documents (
    shipment_reference TEXT NOT NULL
        CHECK (shipment_reference <> '' AND shipment_reference = btrim(shipment_reference)),
    document_id UUID NOT NULL REFERENCES public.documents(id),
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (shipment_reference, document_id)
);

ALTER TABLE public.shipment_documents ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.shipment_documents
    FROM PUBLIC, anon, authenticated, service_role;

GRANT SELECT, INSERT ON public.shipment_documents TO service_role;

COMMIT;
