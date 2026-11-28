CREATE TABLE "Accounts" (
  "account_id" REAL,
  "customer_id" REAL,
  "account_name" TEXT,
  "other_account_details" TEXT
);

CREATE TABLE "Customers" (
  "customer_id" REAL,
  "customer_first_name" TEXT,
  "customer_last_name" TEXT,
  "customer_address" TEXT,
  "customer_phone" TEXT,
  "customer_email" TEXT,
  "other_customer_details" TEXT
);

CREATE TABLE "Customers_Cards" (
  "card_id" REAL,
  "customer_id" REAL,
  "card_type_code" TEXT,
  "card_number" TEXT,
  "date_valid_from" TEXT,
  "date_valid_to" TEXT,
  "other_card_details" TEXT
);

CREATE TABLE "Financial_Transactions" (
  "transaction_id" REAL,
  "previous_transaction_id" REAL,
  "account_id" REAL,
  "card_id" REAL,
  "transaction_type" TEXT,
  "transaction_date" TEXT,
  "transaction_amount" REAL,
  "transaction_comment" TEXT,
  "other_transaction_details" TEXT
);
