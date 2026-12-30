"""Performance lab. Launch a fresh Python process per configuration."""
from time import perf_counter
from statistics import median
import os, sys
# A computer name containing "_" makes Spark fail with "Invalid Spark URL".
os.environ.setdefault("SPARK_LOCAL_HOSTNAME","localhost")
from pyspark.sql import SparkSession, functions as F
n=int(sys.argv[1]) if len(sys.argv)>1 else 100000
spark=(SparkSession.builder.master("local[2]").appName("RetailIQ")
       .config("spark.sql.shuffle.partitions","8")
       .config("spark.sql.adaptive.enabled","false")
       .config("spark.sql.autoBroadcastJoinThreshold","-1").getOrCreate())
sales=spark.range(n).selectExpr("id","id % 1000 AS sku","1 + id % 5 AS units")
dim=spark.range(1000).selectExpr("id AS sku","id % 13 AS category")
results=[]
for name,d in [("sort-merge",dim),("broadcast",F.broadcast(dim))]:
    def query():
        return sales.join(d,"sku").groupBy("category").sum("units")
    query().explain("formatted")
    samples=[]
    for i in range(4):
        # Build a new query each time. Collecting the same DataFrame again lets
        # Spark reuse shuffle files, so later trials would skip the join work.
        q=query()
        t=perf_counter()
        answer=sorted(tuple(x) for x in q.collect()) # exactly 13 small totals at target sizes
        if i: samples.append(round(perf_counter()-t,4))
    print(name, samples, "median",median(samples),"total",sum(v for _,v in answer))
    results.append(answer)
assert results[0]==results[1]
spark.stop()
