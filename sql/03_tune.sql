-- Run once. Test one change at a time for attribution. Keep only justified indexes.
SET search_path TO fde,public;
CREATE INDEX latest_per_store ON sales(store,sold_at DESC);
CREATE INDEX product_time ON sales(sku,sold_at);
CREATE INDEX time_range ON sales(sold_at);
CREATE INDEX store_product ON sales(store,sku) INCLUDE (units,cents);
CREATE INDEX big_lines ON sales(cents) WHERE units=5;
ANALYZE sales;
-- For Q3, compare this equivalent range with the original cast.
EXPLAIN (ANALYZE,BUFFERS) SELECT sum(units) FROM sales
WHERE sold_at>=timestamp '2026-02-14' AND sold_at<timestamp '2026-02-15';
SELECT pg_size_pretty(pg_indexes_size('fde.sales')) AS index_size;
