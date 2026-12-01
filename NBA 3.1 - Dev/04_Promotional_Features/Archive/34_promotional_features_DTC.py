# Databricks notebook source
# DBTITLE 1,DTC Features — NBA 3.1
# MAGIC %md
# MAGIC ## 34 — Promotional Features: DTC (Direct Buy + Social)
# MAGIC
# MAGIC DMA-level ad impressions and clicks from Direct Buy vendors and Meta/IG social.
# MAGIC No rolling windows — raw monthly aggregates (Variant C).
# MAGIC **Source:** Non-personal skill §6 + §7.  
# MAGIC **Output:** 10 features (8 Direct Buy + 2 Meta/IG) at DMA × month grain.

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, upper

# COMMAND ----------

# DBTITLE 1,Config: Paths
BASE_VOLUME = (
    "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/"
    "kerendia_nba_3_volume/hcp_level_model"
)

# Source data (ops pipeline outputs)
DIRECT_BUYS_PATH = f"{BASE_VOLUME}/ops_pipeline/query_output/kerendia_nba_3_0_hcp_model_DirectBuys"
SOCIAL_PATH = f"{BASE_VOLUME}/ops_pipeline/query_output/kerendia_nba_3_0_hcp_model_social"

# Output
OUTPUT_PATH = f"{BASE_VOLUME}/dev_folder/notebook_output/kerendia_nba_3_hcp_model_DTC_PROMOTION.parquet"

# COMMAND ----------

# DBTITLE 1,DTC Column Sanitization
def sanitize_dtc(name):
    """DTC-specific column sanitization."""
    return (name.replace(", ", " ").replace("+", "and").replace("/", " or ")
            .replace("-", "_").replace(" ", "_").replace("__", "_")
            .replace("(", "").replace(")", "").replace("&", "").upper())

# COMMAND ----------

# DBTITLE 1,Load Direct Buy Data
# Single consolidated Delta table for all 4 vendors
df_db = spark.read.format("delta").load(DIRECT_BUYS_PATH)
print(f"Direct Buy data: {df_db.count()} rows")
print(f"Columns: {df_db.columns}")
df_db.show(5)

# Show vendors
df_db.select("VENDOR").distinct().show()

# COMMAND ----------

# DBTITLE 1,Direct Buy: Pivot by Vendor
# Rename MONTH -> DATA_MONTH
df_db = df_db.withColumnRenamed("MONTH", "DATA_MONTH")

# Pivot by vendor: impressions and clicks per DMA x month
vendors = [row.VENDOR for row in df_db.select("VENDOR").distinct().collect()]

df_db_pivot = df_db.groupBy("DMA_Code", "DATA_MONTH").pivot("VENDOR", vendors).agg(
    F.sum("IMPRESSIONS").alias("TOTAL_IMPRESSIONS"),
    F.sum("CLICKS").alias("TOTAL_CLICKS")
).fillna(0)

# Sanitize column names and add DTC_PROMOTION_ prefix — batch rename via .toDF()
new_names = [c if c in ("DMA_Code", "DATA_MONTH") else f"DTC_PROMOTION_{sanitize_dtc(c)}"
             for c in df_db_pivot.columns]
df_db_pivot = df_db_pivot.toDF(*new_names)

print(f"Direct Buy pivoted: {df_db_pivot.count()} rows, {len(df_db_pivot.columns)} columns")
df_db_pivot.show(5)

# COMMAND ----------

# DBTITLE 1,Load Social Data
# Social Delta table (FB+IG)
df_social = spark.read.format("delta").load(SOCIAL_PATH)
df_social = df_social.withColumnRenamed("MONTH", "DATA_MONTH")
print(f"Social data: {df_social.count()} rows")
df_social.show(5)

# COMMAND ----------

# DBTITLE 1,Social: Pivot by Vendor
vendors_social = [row.VENDOR for row in df_social.select("VENDOR").distinct().collect()]

df_social_pivot = df_social.groupBy("DMA_Code", "DATA_MONTH").pivot("VENDOR", vendors_social).agg(
    F.sum("IMPRESSIONS").alias("TOTAL_IMPRESSIONS"),
    F.sum("CLICKS").alias("TOTAL_CLICKS")
).fillna(0)

# Sanitize and prefix — batch rename via .toDF()
new_names = [c if c in ("DMA_Code", "DATA_MONTH") else f"DTC_PROMOTION_{sanitize_dtc(c)}"
             for c in df_social_pivot.columns]
df_social_pivot = df_social_pivot.toDF(*new_names)

print(f"Social pivoted: {df_social_pivot.count()} rows, {len(df_social_pivot.columns)} columns")

# COMMAND ----------

# DBTITLE 1,Merge Direct Buy + Social
# Outer join on DMA_Code + DATA_MONTH
df_dtc = df_db_pivot.join(df_social_pivot, on=["DMA_Code", "DATA_MONTH"], how="outer").fillna(0)

print(f"Combined DTC output: {df_dtc.count()} rows, {len(df_dtc.columns)} columns")
print(f"Columns: {df_dtc.columns}")
df_dtc.show(5)

# COMMAND ----------

# DBTITLE 1,Write Output
df_dtc.write.format("parquet").mode("overwrite").save(OUTPUT_PATH)
print(f"Written to: {OUTPUT_PATH}")