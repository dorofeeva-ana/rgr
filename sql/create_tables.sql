CREATE TABLE clients (
    client_id  serial PRIMARY KEY,
    full_name  varchar(100) NOT NULL,
    phone      varchar(13)  NOT NULL UNIQUE,
    email      varchar(100) UNIQUE
);

CREATE TABLE accounts (
    account_id serial PRIMARY KEY,
    iban       char(29) NOT NULL UNIQUE,
    currency   char(3)  NOT NULL,
    opened_on  date     NOT NULL
);

CREATE TABLE client_accounts (
    client_id  integer     NOT NULL REFERENCES clients (client_id),
    account_id integer     NOT NULL REFERENCES accounts (account_id),
    role       varchar(20) NOT NULL,
    PRIMARY KEY (client_id, account_id)
);

CREATE TABLE operations (
    operation_id   serial PRIMARY KEY,
    account_id     integer        NOT NULL REFERENCES accounts (account_id),
    operation_type varchar(20)    NOT NULL,
    amount         numeric(12, 2) NOT NULL,
    performed_at   timestamptz    NOT NULL
);
