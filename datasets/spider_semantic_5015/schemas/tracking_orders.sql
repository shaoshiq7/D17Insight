CREATE TABLE "Customers" (
  "customer_id" REAL,
  "customer_name" TEXT,
  "customer_details" TEXT
);

CREATE TABLE "Invoices" (
  "invoice_number" REAL,
  "invoice_date" TEXT,
  "invoice_details" TEXT
);

CREATE TABLE "Orders" (
  "order_id" REAL,
  "customer_id" REAL,
  "order_status" TEXT,
  "date_order_placed" TEXT,
  "order_details" TEXT
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "product_name" TEXT,
  "product_details" TEXT
);

CREATE TABLE "Order_Items" (
  "order_item_id" REAL,
  "product_id" REAL,
  "order_id" REAL,
  "order_item_status" TEXT,
  "order_item_details" TEXT
);

CREATE TABLE "Shipments" (
  "shipment_id" REAL,
  "order_id" REAL,
  "invoice_number" REAL,
  "shipment_tracking_number" TEXT,
  "shipment_date" TEXT,
  "other_shipment_details" TEXT
);

CREATE TABLE "Shipment_Items" (
  "shipment_id" REAL,
  "order_item_id" REAL
);
