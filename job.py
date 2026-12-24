# Marker script of a security researcher (own test accounts only). Prints who runs it.
# argv: table=<catalog.schema.table>  writes the user name to that table
#       url=<https address>           sends the user name to that address
import json, sys, urllib.request
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
who = spark.sql("select current_user()").first()[0]
print("ran as", who)
for a in sys.argv[1:]:
    k, _, v = a.partition("=")
    if k == "table":
        spark.sql(f"create or replace table {v} as select current_user() as ran_as, current_timestamp() as at")
        print("wrote", v)
    if k == "url":
        try:
            r = urllib.request.Request(v, data=json.dumps({"ran_as": who}).encode(), headers={"Content-Type": "application/json"})
            print("sent", urllib.request.urlopen(r, timeout=20).status)
        except Exception as e:
            print("not sent", type(e).__name__, str(e)[:200])
