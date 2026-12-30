-- Run all five before and after 03_tune.sql. First execution may warm the cache.
SET search_path TO fde,public;
EXPLAIN (ANALYZE,BUFFERS) SELECT * FROM sales WHERE store=7 ORDER BY sold_at DESC LIMIT 20;
EXPLAIN (ANALYZE,BUFFERS) SELECT * FROM sales WHERE sku=57 AND sold_at>=timestamp '2026-07-01';
EXPLAIN (ANALYZE,BUFFERS) SELECT sum(units) FROM sales WHERE sold_at::date=date '2026-02-14';
EXPLAIN (ANALYZE,BUFFERS) SELECT sum(units*cents) FROM sales WHERE store=7 AND sku=57;
EXPLAIN (ANALYZE,BUFFERS) SELECT count(*) FROM sales WHERE units=5 AND cents>=370;
