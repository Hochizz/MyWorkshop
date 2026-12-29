CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS flags (
    id SERIAL PRIMARY KEY,
    code TEXT NOT NULL
);

INSERT INTO items (name, description) VALUES
    ('alpha', 'First sample item'),
    ('beta', 'Second sample item');

INSERT INTO flags (code) VALUES
    ('CODE213{dummy_test_flag}');