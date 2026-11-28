CREATE TABLE "Ref_Characteristic_Types" (
  "characteristic_type_code" TEXT,
  "characteristic_type_description" TEXT
);

CREATE TABLE "Ref_Colors" (
  "color_code" TEXT,
  "color_description" TEXT
);

CREATE TABLE "Ref_Product_Categories" (
  "product_category_code" TEXT,
  "product_category_description" TEXT,
  "unit_of_measure" TEXT
);

CREATE TABLE "Characteristics" (
  "characteristic_id" REAL,
  "characteristic_type_code" TEXT,
  "characteristic_data_type" TEXT,
  "characteristic_name" TEXT,
  "other_characteristic_details" TEXT
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "color_code" TEXT,
  "product_category_code" TEXT,
  "product_name" TEXT,
  "typical_buying_price" TEXT,
  "typical_selling_price" TEXT,
  "product_description" TEXT,
  "other_product_details" TEXT
);

CREATE TABLE "Product_Characteristics" (
  "product_id" REAL,
  "characteristic_id" REAL,
  "product_characteristic_value" TEXT
);
