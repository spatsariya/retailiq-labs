"""Local Spark file source. Run in a new lab folder for a fresh checkpoint."""
import json, os, uuid, sqlite3
from pathlib import Path
os.environ.setdefault("SPARK_LOCAL_HOSTNAME","localhost")
from pyspark.sql import SparkSession
from key.replay import setup, apply
base=Path("out/stream").resolve()
source=base/"incoming"
source.mkdir(exist_ok=True,parents=True)
spark=SparkSession.builder.master("local[2]").appName("SmallStream").getOrCreate()
def sink(batch,epoch):
    db=sqlite3.connect(base/"stock.db")
    try:
        setup(db)
        rows=[tuple(row) for row in batch.collect()] # tiny batches only
        print("epoch",epoch,"stock",apply(db,rows))
    finally:
        db.close()
stream=spark.readStream.schema("id string, sku string, units long").json(source.as_uri())
for payload in [[("t1",3),("t2",2)],[("t1",3),("t3",1)]]:
    tmp=base/"pending.json"
    tmp.write_text("".join(json.dumps(dict(id=i,sku="CRO",units=n))+"\n" for i,n in payload))
    tmp.replace(source/(uuid.uuid4().hex+".json"))
    q=(stream.writeStream.foreachBatch(sink).option("checkpointLocation",(base/"chk").as_uri())
       .trigger(availableNow=True).start())
    q.awaitTermination()
spark.stop()
