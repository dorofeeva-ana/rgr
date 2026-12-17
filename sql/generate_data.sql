INSERT INTO clients (full_name, phone, email)
SELECT
    (ARRAY['Шевченко','Коваленко','Бондаренко','Мельник','Мороз'])[1 + floor(random() * 5)::int]
        || ' ' ||
    (ARRAY['Олена','Марія','Ірина','Андрій','Тарас','Богдан'])[1 + floor(random() * 6)::int],
    new_phones.phone,
    CASE WHEN random() < 0.8 THEN 'client' || substr(new_phones.phone, 2) || '@example.com' END
FROM (
    SELECT DISTINCT '+380' || (100000000 + floor(random() * 900000000)::int) AS phone
    FROM generate_series(1, 1000 * 2)
) AS new_phones
WHERE NOT EXISTS (SELECT 1 FROM clients WHERE clients.phone = new_phones.phone)
LIMIT 1000;

INSERT INTO accounts (iban, currency, opened_on)
SELECT
    new_ibans.iban,
    (ARRAY['UAH','USD','EUR'])[1 + floor(random() * 3)::int],
    date '2020-01-01' + floor(random() * (current_date - date '2020-01-01'))::int
FROM (
    SELECT DISTINCT 'UA' || (10 + floor(random() * 90)::int)
        || '300001' || '000002600'
        || (1000000000 + floor(random() * 9000000000)::bigint) AS iban
    FROM generate_series(1, 2000 * 2)
) AS new_ibans
WHERE NOT EXISTS (SELECT 1 FROM accounts WHERE accounts.iban = new_ibans.iban)
LIMIT 2000;

INSERT INTO client_accounts (client_id, account_id, role)
SELECT
    all_clients.client_ids[1 + floor(random() * cardinality(all_clients.client_ids))::int],
    accounts.account_id,
    'власник'
FROM accounts
CROSS JOIN (SELECT array_agg(client_id) AS client_ids FROM clients) AS all_clients
WHERE NOT EXISTS (
    SELECT 1 FROM client_accounts
    WHERE client_accounts.account_id = accounts.account_id
);

INSERT INTO operations (account_id, operation_type, amount, performed_at)
SELECT
    accounts.account_id,
    (ARRAY['поповнення','списання'])[1 + floor(random() * 2)::int],
    round((10 + random() * 9990)::numeric, 2),
    accounts.opened_on + random() * (now() - accounts.opened_on)
FROM (
    SELECT all_accounts.account_ids[1 + floor(random() * cardinality(all_accounts.account_ids))::int]
        AS account_id
    FROM generate_series(1, 100000)
    CROSS JOIN (SELECT array_agg(account_id) AS account_ids FROM accounts) AS all_accounts
) AS random_accounts
JOIN accounts ON accounts.account_id = random_accounts.account_id;

