INSERT INTO clients (full_name, phone, email) VALUES
    ('Дорофеєва Анастасія', '+380501112233', 'nastia@example.com'),
    ('Дорофеєва Наталі',    '+380672223344', 'natali@example.com'),
    ('Данелія Софа',        '+380933334455', NULL);

INSERT INTO accounts (iban, currency, opened_on) VALUES
    ('UA113000010000026001234567890', 'UAH', '2026-01-15'),
    ('UA223000010000026009876543210', 'USD', '2026-03-20'),
    ('UA333000010000026005555555555', 'EUR', '2026-05-10');

INSERT INTO client_accounts (client_id, account_id, role) VALUES
    (1, 1, 'власник'),
    (1, 2, 'довірена особа'),
    (2, 2, 'власник'),
    (3, 3, 'власник');

INSERT INTO operations (account_id, operation_type, amount, performed_at) VALUES
    (1, 'поповнення', 5000.00, '2026-12-01 10:15+00'),
    (1, 'списання',    350.50, '2026-12-02 18:40+00'),
    (2, 'поповнення',  200.00, '2026-12-05 12:00+00'),
    (3, 'поповнення',  150.00, '2026-12-07 09:30+00');
