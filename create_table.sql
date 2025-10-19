CREATE TABLE IF NOT EXISTS legislators (
    govtrack_id INTEGER PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    birthday DATE,
    gender CHAR(1),
    type VARCHAR(10),
    state CHAR(2),
    district INTEGER,
    party VARCHAR(50),
    url TEXT
);
