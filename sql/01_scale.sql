-- In a NEW disposable PostgreSQL database named retailiq_lab. Run once.
CREATE SCHEMA fde;
SET search_path TO fde,public;
CREATE TABLE products (sku int PRIMARY KEY, label text NOT NULL);
INSERT INTO products SELECT i, 'Product ' || i FROM generate_series(0,999) AS t(i);
CREATE TABLE sales (
 id bigint PRIMARY KEY, store int NOT NULL, sku int NOT NULL REFERENCES products,
 sold_at timestamp NOT NULL, units int NOT NULL CHECK(units>0), cents int NOT NULL CHECK(cents>0)
);
INSERT INTO sales
SELECT i, (i*17)%101, (i*13)%1000,
       timestamp '2026-01-01' + i * interval '20 seconds', i%5+1, 100+(i%29)*10
FROM generate_series(1,1000000) AS t(i);
ANALYZE sales;
SELECT count(*),sum(units),sum(units*cents) FROM sales;
CREATE VIEW day_totals AS
 SELECT store,sold_at::date AS day,sum(units) AS units,sum(units*cents) AS revenue
 FROM sales GROUP BY 1,2;
WITH roll AS (
 SELECT store,day,units, revenue, lag(revenue) OVER(PARTITION BY store ORDER BY day) AS prev
 FROM day_totals
)
SELECT *,revenue-prev AS delta FROM roll WHERE store=7 ORDER BY day LIMIT 10;
CREATE TABLE stock (sku int PRIMARY KEY, qty int NOT NULL CHECK(qty>=0));
INSERT INTO stock VALUES(7,20);
CREATE PROCEDURE reserve(p_sku int, n int) LANGUAGE plpgsql AS $$
BEGIN
 UPDATE fde.stock SET qty=qty-n WHERE sku=p_sku AND n>0 AND qty>=n;
 IF NOT FOUND THEN RAISE EXCEPTION 'reservation rejected'; END IF;
END; $$;
BEGIN;
CALL reserve(7,3);
SELECT * FROM stock;
ROLLBACK;
SELECT * FROM stock;
