CREATE TABLE "Investors" (
  "investor_id" REAL,
  "Investor_details" TEXT
);

CREATE TABLE "Lots" (
  "lot_id" REAL,
  "investor_id" REAL,
  "lot_details" TEXT
);

CREATE TABLE "Ref_Transaction_Types" (
  "transaction_type_code" TEXT,
  "transaction_type_description" TEXT
);

CREATE TABLE "Transactions" (
  "transaction_id" REAL,
  "investor_id" REAL,
  "transaction_type_code" TEXT,
  "date_of_transaction" TEXT,
  "amount_of_transaction" REAL,
  "share_count" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Sales" (
  "sales_transaction_id" REAL,
  "sales_details" TEXT
);

CREATE TABLE "Purchases" (
  "purchase_transaction_id" REAL,
  "purchase_details" TEXT
);

CREATE TABLE "Transactions_Lots" (
  "transaction_id" REAL,
  "lot_id" REAL
);
