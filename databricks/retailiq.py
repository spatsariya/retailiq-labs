# Databricks notebook source
# MAGIC %md
# MAGIC # RetailIQ | Sales reconciliation
# MAGIC Use a PERSONAL scratch catalog with schema creation rights. This lab replaces only its own named demo tables. Run in a fresh schema. To repeat the same CSV, keep the same schema. Upload sales.csv and daily.csv via Add data as managed tables called raw_sales and raw_daily there. Verify that the header is used. Run the first cell separately before upload.

# COMMAND ----------
catalog = spark.sql("SELECT current_catalog()").first()[0]
print("Chosen catalog",catalog)
spark.sql("CREATE SCHEMA IF NOT EXISTS retailiq_course_v1")
spark.sql("USE SCHEMA retailiq_course_v1")
print(spark.sql("SELECT current_catalog(), current_schema()").first())

# COMMAND ----------
# MAGIC %md
# MAGIC Upload the two CSVs now. Ensure your tables live in the printed catalog and schema.

# COMMAND ----------
assert spark.sql("SELECT count(*) FROM raw_sales").first()[0] == 1344
assert spark.sql("SELECT count(*) FROM raw_daily").first()[0] == 672
spark.sql("""CREATE OR REPLACE TABLE bronze_sales USING DELTA AS
 SELECT *, current_timestamp() AS loaded_at FROM raw_sales""")
spark.sql("""CREATE OR REPLACE TEMP VIEW typed AS
 SELECT trim(cast(event_id as string)) AS event_id, try_cast(day as date) AS day,
 store, sku, try_cast(units as int) AS units, try_cast(cents as int) AS cents
 FROM bronze_sales""")
spark.sql("""CREATE OR REPLACE TEMP VIEW valid AS
 SELECT DISTINCT * FROM typed WHERE event_id <> '' AND day IS NOT NULL
 AND store IN ('A','B') AND sku IN ('CRO','MUF','RYE') AND units>0 AND cents>0""")
assert spark.sql("SELECT count(*) = 1344 AND count(DISTINCT event_id) = 1344 FROM valid").first()[0]
# COMMAND ----------
spark.sql("""CREATE TABLE IF NOT EXISTS silver_sales (
 event_id STRING, day DATE, store STRING, sku STRING, units INT, cents INT
 ) USING DELTA""")
spark.sql("""MERGE INTO silver_sales t USING valid s ON t.event_id=s.event_id
 WHEN MATCHED AND (t.units<>s.units OR t.cents<>s.cents OR t.sku<>s.sku OR t.store<>s.store OR t.day<>s.day)
 THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")
# Only for an authoritative snapshot with immutable IDs, no deletes and no out-of-order updates.
assert spark.sql("SELECT count(*) FROM silver_sales").first()[0] == 1344
spark.sql("""CREATE OR REPLACE TEMP VIEW candidate AS
 WITH s AS (SELECT day,store,sku,sum(units) sold,sum(units*cents) revenue_cents
            FROM silver_sales GROUP BY day,store,sku)
 SELECT s.*,cast(d.baked as int) baked,cast(d.waste as int) waste,
 cast(d.dow as int) dow,cast(d.holiday as int) holiday,cast(d.temp_fc as int) temp_fc,
 cast(d.sold as int) expected
 FROM s JOIN raw_daily d ON s.day=cast(d.day as date) AND s.store=d.store AND s.sku=d.sku""")
ok = spark.sql("""SELECT count(*)=672 AND count(DISTINCT day,store,sku)=672
 AND count_if(sold=expected AND baked=sold+waste AND waste>=0)=672
 AND sum(sold)=22063 AND sum(revenue_cents)=7264400 FROM candidate""").first()[0]
assert ok, "Do not publish: input totals do not match"
spark.sql("""CREATE OR REPLACE TABLE gold_daily USING DELTA AS
 SELECT day,store,sku,dow,holiday,temp_fc,baked,sold,waste,revenue_cents FROM candidate""")
display(spark.sql("SELECT sku,sum(sold) units,sum(waste) waste FROM gold_daily GROUP BY sku"))
# COMMAND ----------
display(spark.sql("DESCRIBE HISTORY silver_sales"))
v = spark.sql("DESCRIBE HISTORY silver_sales").first()["version"]
display(spark.sql(f"SELECT count(*) FROM silver_sales VERSION AS OF {int(v)}"))
# COMMAND ----------
# MAGIC %md
# MAGIC Re-run the merge and gold cells. Check totals again. For your own extension, stage a newer correction with a source sequence number. Save the previous version and compare the two versions before restoring the original input.
