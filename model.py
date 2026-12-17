import os
import time

import psycopg
from dotenv import load_dotenv
from psycopg import errors

QUERIES = {
    "clients": {
        "select": """SELECT client_id, full_name, phone, email
                     FROM clients ORDER BY client_id DESC LIMIT 20""",
        "insert": "INSERT INTO clients (full_name, phone, email) VALUES (%s, %s, %s)",
        "update": "UPDATE clients SET full_name = %s, phone = %s, email = %s WHERE client_id = %s",
        "delete": "DELETE FROM clients WHERE client_id = %s",
    },
    "accounts": {
        "select": """SELECT account_id, iban, currency, opened_on
                     FROM accounts ORDER BY account_id DESC LIMIT 20""",
        "insert": "INSERT INTO accounts (iban, currency, opened_on) VALUES (%s, %s, %s)",
        "update": "UPDATE accounts SET iban = %s, currency = %s, opened_on = %s WHERE account_id = %s",
        "delete": "DELETE FROM accounts WHERE account_id = %s",
    },
    "client_accounts": {
        "select": """SELECT client_id, account_id, role
                     FROM client_accounts ORDER BY account_id DESC, client_id LIMIT 20""",
        "insert": "INSERT INTO client_accounts (client_id, account_id, role) VALUES (%s, %s, %s)",
        "update": "UPDATE client_accounts SET role = %s WHERE client_id = %s AND account_id = %s",
        "delete": "DELETE FROM client_accounts WHERE client_id = %s AND account_id = %s",
    },
    "operations": {
        "select": """SELECT operation_id, account_id, operation_type, amount,
                            to_char(performed_at, 'YYYY-MM-DD HH24:MI')
                     FROM operations ORDER BY operation_id DESC LIMIT 20""",
        "insert": """INSERT INTO operations (account_id, operation_type, amount, performed_at)
                     VALUES (%s, %s, %s, %s)""",
        "update": """UPDATE operations
                     SET account_id = %s, operation_type = %s, amount = %s, performed_at = %s
                     WHERE operation_id = %s""",
        "delete": "DELETE FROM operations WHERE operation_id = %s",
    },
}

GENERATE_QUERIES = {
    "clients": """
        INSERT INTO clients (full_name, phone, email)
        SELECT
            (ARRAY['Шевченко','Коваленко','Бондаренко','Мельник','Мороз'])[1 + floor(random() * 5)::int]
                || ' ' ||
            (ARRAY['Олена','Марія','Ірина','Андрій','Тарас','Богдан'])[1 + floor(random() * 6)::int],
            new_phones.phone,
            CASE WHEN random() < 0.8 THEN 'client' || substr(new_phones.phone, 2) || '@example.com' END
        FROM (
            SELECT DISTINCT '+380' || (100000000 + floor(random() * 900000000)::int) AS phone
            FROM generate_series(1, %(count)s::int * 2)
        ) AS new_phones
        WHERE NOT EXISTS (SELECT 1 FROM clients WHERE clients.phone = new_phones.phone)
        LIMIT %(count)s::int
    """,
    "accounts": """
        INSERT INTO accounts (iban, currency, opened_on)
        SELECT
            new_ibans.iban,
            (ARRAY['UAH','USD','EUR'])[1 + floor(random() * 3)::int],
            date '2020-01-01' + floor(random() * (current_date - date '2020-01-01'))::int
        FROM (
            SELECT DISTINCT 'UA' || (10 + floor(random() * 90)::int)
                || '300001' || '000002600'
                || (1000000000 + floor(random() * 9000000000)::bigint) AS iban
            FROM generate_series(1, %(count)s::int * 2)
        ) AS new_ibans
        WHERE NOT EXISTS (SELECT 1 FROM accounts WHERE accounts.iban = new_ibans.iban)
        LIMIT %(count)s::int
    """,
    "client_accounts": """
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
        )
        LIMIT %(count)s::int
    """,
    "operations": """
        INSERT INTO operations (account_id, operation_type, amount, performed_at)
        SELECT
            accounts.account_id,
            (ARRAY['поповнення','списання'])[1 + floor(random() * 2)::int],
            round((10 + random() * 9990)::numeric, 2),
            accounts.opened_on + random() * (now() - accounts.opened_on)
        FROM (
            SELECT all_accounts.account_ids[1 + floor(random() * cardinality(all_accounts.account_ids))::int]
                AS account_id
            FROM generate_series(1, %(count)s::int)
            CROSS JOIN (SELECT array_agg(account_id) AS account_ids FROM accounts) AS all_accounts
        ) AS random_accounts
        JOIN accounts ON accounts.account_id = random_accounts.account_id
    """,
}

SEARCH_QUERIES = {
    "clients": """
        SELECT clients.full_name, clients.phone, accounts.iban, accounts.currency, accounts.opened_on
        FROM clients
        JOIN client_accounts ON client_accounts.client_id = clients.client_id
        JOIN accounts ON accounts.account_id = client_accounts.account_id
        WHERE clients.full_name LIKE %s
          AND (clients.email IS NOT NULL) = %s
          AND accounts.opened_on BETWEEN %s AND %s
        ORDER BY clients.full_name, accounts.opened_on
    """,
    "operations": """
        SELECT operations.operation_id, accounts.iban, accounts.currency, operations.operation_type,
               operations.amount, to_char(operations.performed_at, 'YYYY-MM-DD HH24:MI')
        FROM operations
        JOIN accounts ON accounts.account_id = operations.account_id
        WHERE operations.operation_type LIKE %s
          AND operations.amount BETWEEN %s AND %s
          AND operations.performed_at::date BETWEEN %s AND %s
        ORDER BY operations.performed_at
    """,
    "totals": """
        SELECT clients.client_id, clients.full_name, accounts.currency,
               count(*) AS operation_count, sum(operations.amount) AS total_amount
        FROM clients
        JOIN client_accounts ON client_accounts.client_id = clients.client_id
        JOIN accounts ON accounts.account_id = client_accounts.account_id
        JOIN operations ON operations.account_id = accounts.account_id
        WHERE clients.full_name LIKE %s
          AND operations.performed_at::date BETWEEN %s AND %s
        GROUP BY clients.client_id, clients.full_name, accounts.currency
        HAVING count(*) >= %s
        ORDER BY total_amount DESC
    """,
}

ERROR_MESSAGES = {
    errors.UniqueViolation: "Запис із таким значенням уже є, а воно має бути унікальним.",
    errors.NotNullViolation: "Обов'язкове поле не заповнено.",
    errors.CheckViolation: "Недопустиме значення: дотримуйтеся формату, указаного в дужках.",
    errors.ForeignKeyViolation: "Клієнта або рахунку з таким кодом немає.",
}


class ModelError(Exception):
    """Помилка зі зрозумілим для користувача текстом."""


class Model:
    """Працює з базою даних."""

    def __init__(self):
        load_dotenv()
        self.connection = psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            autocommit=True,
        )

    def execute(self, query, parameters=()):
        try:
            return self.connection.execute(query, parameters)
        except psycopg.Error as error:
            message = ERROR_MESSAGES.get(type(error), "Перевірте введені значення.")
            if isinstance(error, errors.ForeignKeyViolation) and query.startswith("DELETE"):
                message = "Дію заборонено: запис пов'язаний з іншою таблицею."
            raise ModelError(message) from None

    def get_rows(self, table):
        return self.execute(QUERIES[table]["select"]).fetchall()

    def add_row(self, table, values):
        self.execute(QUERIES[table]["insert"], values)

    def update_row(self, table, values, key):
        return self.execute(QUERIES[table]["update"], values + key).rowcount

    def delete_row(self, table, key):
        return self.execute(QUERIES[table]["delete"], key).rowcount

    def generate_rows(self, table, count):
        return self.execute(GENERATE_QUERIES[table], {"count": count}).rowcount

    def search(self, name, filters):
        """Повертає знайдені рядки та час виконання запиту в мілісекундах."""
        start = time.perf_counter()
        rows = self.execute(SEARCH_QUERIES[name], filters).fetchall()
        return rows, (time.perf_counter() - start) * 1000
