ALTER TABLE clients
    ADD CONSTRAINT clients_phone_check CHECK (phone ~ '^\+380[0-9]{9}$');

ALTER TABLE accounts
    ADD CONSTRAINT accounts_iban_check CHECK (iban ~ '^UA[0-9]{27}$'),
    ADD CONSTRAINT accounts_currency_check CHECK (currency IN ('UAH', 'USD', 'EUR'));

ALTER TABLE client_accounts
    ADD CONSTRAINT client_accounts_role_check CHECK (role IN ('власник', 'довірена особа'));

ALTER TABLE operations
    ADD CONSTRAINT operations_type_check CHECK (operation_type IN ('поповнення', 'списання')),
    ADD CONSTRAINT operations_amount_check CHECK (amount > 0);
