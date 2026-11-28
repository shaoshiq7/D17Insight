CREATE TABLE "Customers" (
  "customer_id" REAL,
  "customer_first_name" TEXT,
  "customer_middle_initial" TEXT,
  "customer_last_name" TEXT,
  "gender" TEXT,
  "email_address" TEXT,
  "login_name" TEXT,
  "login_password" TEXT,
  "phone_number" TEXT,
  "town_city" TEXT,
  "state_county_province" TEXT,
  "country" TEXT
);

CREATE TABLE "Orders" (
  "order_id" REAL,
  "customer_id" REAL,
  "date_order_placed" TEXT,
  "order_details" TEXT
);

CREATE TABLE "Invoices" (
  "invoice_number" REAL,
  "order_id" REAL,
  "invoice_date" TEXT
);

CREATE TABLE "Accounts" (
  "account_id" REAL,
  "customer_id" REAL,
  "date_account_opened" TEXT,
  "account_name" TEXT,
  "other_account_details" TEXT
);

CREATE TABLE "Product_Categories" (
  "production_type_code" TEXT,
  "product_type_description" TEXT,
  "vat_rating" REAL
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "parent_product_id" REAL,
  "production_type_code" TEXT,
  "unit_price" REAL,
  "product_name" TEXT,
  "product_color" TEXT,
  "product_size" TEXT
);

CREATE TABLE "Financial_Transactions" (
  "transaction_id" REAL,
  "account_id" REAL,
  "invoice_number" REAL,
  "transaction_type" TEXT,
  "transaction_date" TEXT,
  "transaction_amount" REAL,
  "transaction_comment" TEXT,
  "other_transaction_details" TEXT
);

CREATE TABLE "Order_Items" (
  "order_item_id" REAL,
  "order_id" REAL,
  "product_id" REAL,
  "product_quantity" TEXT,
  "other_order_item_details" TEXT
);

CREATE TABLE "Invoice_Line_Items" (
  "order_item_id" REAL,
  "invoice_number" REAL,
  "product_id" REAL,
  "product_title" TEXT,
  "product_quantity" TEXT,
  "product_price" REAL,
  "derived_product_cost" REAL,
  "derived_vat_payable" REAL,
  "derived_total_cost" REAL
);
