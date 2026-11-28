CREATE TABLE "Addresses" (
  "address_id" REAL,
  "address_content" TEXT,
  "city" TEXT,
  "zip_postcode" TEXT,
  "state_province_county" TEXT,
  "country" TEXT,
  "other_address_details" TEXT
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "product_details" TEXT
);

CREATE TABLE "Customers" (
  "customer_id" REAL,
  "payment_method" TEXT,
  "customer_name" TEXT,
  "date_became_customer" TEXT,
  "other_customer_details" TEXT
);

CREATE TABLE "Customer_Addresses" (
  "customer_id" REAL,
  "address_id" REAL,
  "date_address_from" TEXT,
  "address_type" TEXT,
  "date_address_to" TEXT
);

CREATE TABLE "Customer_Contact_Channels" (
  "customer_id" REAL,
  "channel_code" TEXT,
  "active_from_date" TEXT,
  "active_to_date" TEXT,
  "contact_number" TEXT
);

CREATE TABLE "Customer_Orders" (
  "order_id" REAL,
  "customer_id" REAL,
  "order_status" TEXT,
  "order_date" TEXT,
  "order_details" TEXT
);

CREATE TABLE "Order_Items" (
  "order_id" REAL,
  "product_id" REAL,
  "order_quantity" TEXT
);
