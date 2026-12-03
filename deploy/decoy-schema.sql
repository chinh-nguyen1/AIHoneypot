-- Disposable data for the decoy's bait queries. Never use the SOC log database
-- or production customer data as the decoy's application database.
CREATE TABLE IF NOT EXISTS raw_logs (
    id BIGINT PRIMARY KEY,
    client_ip VARCHAR(45) NOT NULL,
    raw_payload TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT IGNORE INTO raw_logs (id, client_ip, raw_payload)
VALUES (1, '192.0.2.10', 'TechStore demonstration data');
