CREATE TABLE "storm" (
  "Storm_ID" REAL,
  "Name" TEXT,
  "Dates_active" TEXT,
  "Max_speed" REAL,
  "Damage_millions_USD" REAL,
  "Number_Deaths" REAL
);

CREATE TABLE "region" (
  "Region_id" REAL,
  "Region_code" TEXT,
  "Region_name" TEXT
);

CREATE TABLE "affected_region" (
  "Region_id" REAL,
  "Storm_ID" REAL,
  "Number_city_affected" REAL
);
