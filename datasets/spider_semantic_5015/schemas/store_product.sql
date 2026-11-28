CREATE TABLE "product" (
  "product_id" REAL,
  "product" TEXT,
  "dimensions" TEXT,
  "dpi" REAL,
  "pages_per_minute_color" REAL,
  "max_page_size" TEXT,
  "interface" TEXT
);

CREATE TABLE "store" (
  "Store_ID" REAL,
  "Store_Name" TEXT,
  "Type" TEXT,
  "Area_size" REAL,
  "Number_of_product_category" REAL,
  "Ranking" REAL
);

CREATE TABLE "district" (
  "District_ID" REAL,
  "District_name" TEXT,
  "Headquartered_City" TEXT,
  "City_Population" REAL,
  "City_Area" REAL
);

CREATE TABLE "store_product" (
  "Store_ID" REAL,
  "Product_ID" REAL
);

CREATE TABLE "store_district" (
  "Store_ID" REAL,
  "District_ID" REAL
);
