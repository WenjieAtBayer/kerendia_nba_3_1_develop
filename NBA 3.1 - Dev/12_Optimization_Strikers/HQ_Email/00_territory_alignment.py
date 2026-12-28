# Databricks notebook source
# DBTITLE 1,Territory alignment (shared by 03_01 and 04_01, same rules as 3.0)
# STRIKERS (CR4/CR5 overlay) version, 22 Dec 2026. Copy of 12_Optimization_Shared/00_territory_alignment with the overlay rules of
# 16_Integration_Output/.../03_Overlay_Territory_Integration_Output. Loaded with %run after 00_settings.
# 1. Target HCPs: Kerendia CR4/CR5 targeting list (Snowflake PHCDW_TARGETING.CP_KER_HCP, FF IN CR4/CR5) -> BH_ID, territory, ZIP.
# 2. Other HCPs: best-affiliation ZIP (PUB.CUST_MDM_BEST_AFFL_PUBLISH_PD_OUTP_STATIC) -> territory (overlay ZIP-territory file
#    zip_terr_mapping_striker_path), kept when the specialty fits the team: CR4 (..A) = PCP / ENDO, CR5 (..B) = CARD / NEPH / HOS / OTHER,
#    other territories kept. Missing specialty, OTHERS and OBGYN count as PCP. Target HCPs win over this source.
# 3. Territories ending in CZ are dropped (as in the overlay integration notebook).
# 4. BH_ID -> PROVIDER_ID: 3.0 mapping table SOURCE_PROVIDER_BHID_NPI_MAPPING.
# 5. Only territories in the overlay pharma roster (kerendia_overlay_pharma_roster_path, Nov 2026, 179 territories) are kept.

def build_hcp_territory():
    target = Get_Data_Snowflakes("""
        SELECT DISTINCT BAYER_ID AS BH_ID, TERR_NUM AS TERR_ID, ZIP_CODE
        FROM PHCDW.PHCDW_TARGETING.CP_KER_HCP
        WHERE FF IN ('CR4', 'CR5') AND ((UPPER(PRODUCT_1) = 'KERENDIA') OR (UPPER(PRODUCT_2) = 'KERENDIA'))""")
    bh_map = spark.sql("""SELECT DISTINCT CAST(PROVIDER_ID AS STRING) AS PROVIDER_ID, BH_ID
                          FROM `ph-com-ai-us-prod-catalog-2553213839599380`.kerendia_nba_3.SOURCE_PROVIDER_BHID_NPI_MAPPING""")
    target = target.join(bh_map, on="BH_ID", how="inner").withColumn("SOURCE", lit("TARGET"))

    geo = (Get_Data_Snowflakes("SELECT DISTINCT BH_ID, HCP_ZIP AS ZIP_CODE FROM PHCDW.PUB.CUST_MDM_BEST_AFFL_PUBLISH_PD_OUTP_STATIC")
           .select("BH_ID", "ZIP_CODE").distinct().withColumn("ZIP_CODE", regexp_replace("ZIP_CODE", r"^0+", "")))
    terr = (spark.createDataFrame(pd.read_csv(zip_terr_mapping_striker_path))
            .select(col("ZIP").cast("string").alias("ZIP_CODE"), col("GEO_NUM").cast("string").alias("TERR_ID"))
            .withColumn("ZIP_CODE", regexp_replace("ZIP_CODE", r"^0+", "")))
    other = (geo.join(terr, on="ZIP_CODE", how="inner")
             .withColumn("CR_ZIP_TERR", when(col("TERR_ID").rlike(r"^\d+A$"), "CR4")
                         .when(col("TERR_ID").rlike(r"^\d+B$"), "CR5").otherwise("OTHER")))
    prof = Get_Data_Snowflakes("SELECT DISTINCT BH_ID, HCP_SPECIALTY AS SPECIALTY_CODE FROM PHCDW.PUB.CUST_MDM_BEST_AFFL_PUBLISH_PD_OUTP_STATIC")
    spec = spark.createDataFrame(pd.read_csv(specialty_cd_to_group_mapping_path)).withColumnRenamed("Specialty Code", "SPECIALTY_CODE")
    other = (other.join(prof, on="BH_ID", how="left").join(spec, on="SPECIALTY_CODE", how="left")
             .withColumnRenamed("Specialty Grouping (Non ONC)", "SPECIALTY")
             .drop("Specialty Desc", "SPECIALTY_CODE", "COLUMN (NBRX, TRXS) To be added").drop_duplicates()
             .withColumn("SPECIALTY", when(col("SPECIALTY").isin("OTHERS", "OBGYN") | col("SPECIALTY").isNull(), "PCP")
                         .otherwise(col("SPECIALTY")))
             .filter(((col("CR_ZIP_TERR") == "CR4") & col("SPECIALTY").isin("PCP", "ENDO")) |
                     ((col("CR_ZIP_TERR") == "CR5") & col("SPECIALTY").isin("CARD", "NEPH", "HOS", "OTHER")) |
                     (col("CR_ZIP_TERR") == "OTHER"))
             .drop("CR_ZIP_TERR", "SPECIALTY")
             .join(bh_map, on="BH_ID", how="inner").withColumn("SOURCE", lit("NON_TARGET")))
    keep = ["PROVIDER_ID", "BH_ID", "TERR_ID", "ZIP_CODE", "SOURCE"]
    other = other.select(*keep).join(target.select("PROVIDER_ID").distinct(), on="PROVIDER_ID", how="left_anti")
    total = target.select(*keep).unionByName(other)
    total = total.filter(~col("TERR_ID").rlike("CZ$"))   # Strikers: drop CZ territories
    print(f"territory sources: target {target.select('PROVIDER_ID').distinct().count():,} HCPs, "
          f"other {other.select('PROVIDER_ID').distinct().count():,} HCPs, {total.select('TERR_ID').distinct().count():,} territories")
    return total


def load_core_roster():
    """Strikers: the overlay (CR4/CR5) roster; name kept so the cloned notebooks work unchanged."""
    return (spark.read.csv(kerendia_overlay_pharma_roster_path, header=True, inferSchema=True)
            .select(col("GEO CODE").cast("string").alias("TERR_ID")).distinct())


def align_to_territories(df_counterfactuals, group):
    """Adds territory, BH_ID, ZIP, SOURCE; writes the HCPs without territory / outside the roster (3.0 outputs) and
    returns the rows on roster territories. group: 'existing_writers' or 'new_writers'."""
    total = build_hcp_territory()
    hcps = df_counterfactuals.select("PROVIDER_ID").distinct()
    save_delta(hcps.join(total.select("PROVIDER_ID").distinct(), on="PROVIDER_ID", how="left_anti"),
               f"{group}_terr_alignment_not_found")
    w_geo = df_counterfactuals.join(total, on="PROVIDER_ID", how="left").filter(col("TERR_ID").isNotNull())
    roster = load_core_roster()
    save_delta(w_geo.join(roster, on="TERR_ID", how="left_anti").select("PROVIDER_ID", "TERR_ID").distinct(),
               f"{group}_not_found_in_roster")
    w_geo = w_geo.join(roster, on="TERR_ID", how="inner")
    n_in, n_out = hcps.count(), w_geo.select("PROVIDER_ID").distinct().count()
    print(f"{group}: {n_in:,} HCPs in, {n_out:,} on roster territories ({w_geo.select('TERR_ID').distinct().count():,} territories)")
    return w_geo
