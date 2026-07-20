CREATE TABLE IF NOT EXISTS raw_transactions (
    id SERIAL PRIMARY KEY,
    transaction_ref TEXT NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    transaction_date DATE NOT NULL,
    status TEXT NOT NULL
);

INSERT INTO raw_transactions (transaction_ref, amount, transaction_date, status) VALUES
    ('TXN-0001', 125.50, '2026-07-01', 'settled'),
    ('TXN-0002', 89.99, '2026-07-02', 'settled'),
    ('TXN-0003', 42.10, '2026-07-03', 'pending');
