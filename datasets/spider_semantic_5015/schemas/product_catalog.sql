CREATE TABLE "Attribute_Definitions" (
  "attribute_id" REAL,
  "attribute_name" TEXT,
  "attribute_data_type" TEXT
);

CREATE TABLE "Catalogs" (
  "catalog_id" REAL,
  "catalog_name" TEXT,
  "catalog_publisher" TEXT,
  "date_of_publication" TEXT,
  "date_of_latest_revision" TEXT
);

CREATE TABLE "Catalog_Structure" (
  "catalog_level_number" REAL,
  "catalog_id" REAL,
  "catalog_level_name" TEXT
);

CREATE TABLE "Catalog_Contents" (
  "catalog_entry_id" REAL,
  "catalog_level_number" REAL,
  "parent_entry_id" REAL,
  "previous_entry_id" REAL,
  "next_entry_id" REAL,
  "catalog_entry_name" TEXT,
  "product_stock_number" TEXT,
  "price_in_dollars" REAL,
  "price_in_euros" REAL,
  "price_in_pounds" REAL,
  "capacity" TEXT,
  "length" TEXT,
  "height" TEXT,
  "width" TEXT
);

CREATE TABLE "Catalog_Contents_Additional_Attributes" (
  "catalog_entry_id" REAL,
  "catalog_level_number" REAL,
  "attribute_id" REAL,
  "attribute_value" TEXT
);
