BEGIN;

CREATE TABLE public.documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    filename TEXT NOT NULL,

    document_type TEXT NOT NULL DEFAULT 'unknown',

    sha256_hash TEXT NOT NULL UNIQUE
        CHECK (sha256_hash ~ '^[0-9a-f]{64}$'),

    file_size BIGINT NOT NULL
        CHECK (file_size > 0),

    page_count INTEGER NOT NULL
        CHECK (page_count > 0),

    status TEXT NOT NULL DEFAULT 'received'
        CHECK (status IN (
            'received',
            'processing',
            'processed',
            'review_required',
            'rejected'
        )),

    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_documents_type
    ON public.documents(document_type);

CREATE INDEX idx_documents_status
    ON public.documents(status);

CREATE INDEX idx_documents_received_at
    ON public.documents(received_at);

ALTER TABLE public.documents
    ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.documents
    FROM PUBLIC, anon, authenticated, service_role;

GRANT SELECT, INSERT ON public.documents
    TO service_role;

COMMIT;