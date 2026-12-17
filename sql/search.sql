-- 1. Рахунки клієнтів за ПІБ, наявністю email та датою відкриття
SELECT clients.full_name, clients.phone, accounts.iban, accounts.currency, accounts.opened_on
FROM clients
JOIN client_accounts ON client_accounts.client_id = clients.client_id
JOIN accounts ON accounts.account_id = client_accounts.account_id
WHERE clients.full_name LIKE 'Мельник%'
  AND (clients.email IS NOT NULL) = True
  AND accounts.opened_on BETWEEN '2025-01-01' AND '2025-12-31'
ORDER BY clients.full_name, accounts.opened_on;

-- 2. Операції за типом, сумою та датою
SELECT operations.operation_id, accounts.iban, accounts.currency, operations.operation_type,
       operations.amount, to_char(operations.performed_at, 'YYYY-MM-DD HH24:MI')
FROM operations
JOIN accounts ON accounts.account_id = operations.account_id
WHERE operations.operation_type LIKE 'спис%'
  AND operations.amount BETWEEN 9000 AND 10000
  AND operations.performed_at::date BETWEEN '2026-01-01' AND '2026-06-30'
ORDER BY operations.performed_at;

-- 3. Підсумки операцій клієнтів
SELECT clients.client_id, clients.full_name, accounts.currency,
       count(*) AS operation_count, sum(operations.amount) AS total_amount
FROM clients
JOIN client_accounts ON client_accounts.client_id = clients.client_id
JOIN accounts ON accounts.account_id = client_accounts.account_id
JOIN operations ON operations.account_id = accounts.account_id
WHERE clients.full_name LIKE 'Мороз%'
  AND operations.performed_at::date BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY clients.client_id, clients.full_name, accounts.currency
HAVING count(*) >= 50
ORDER BY total_amount DESC;
