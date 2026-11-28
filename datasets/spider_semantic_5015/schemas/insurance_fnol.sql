CREATE TABLE "Customers" (
  "Customer_ID" REAL,
  "Customer_name" TEXT
);

CREATE TABLE "Services" (
  "Service_ID" REAL,
  "Service_name" TEXT
);

CREATE TABLE "Available_Policies" (
  "Policy_ID" REAL,
  "policy_type_code" TEXT,
  "Customer_Phone" TEXT
);

CREATE TABLE "Customers_Policies" (
  "Customer_ID" REAL,
  "Policy_ID" REAL,
  "Date_Opened" TEXT,
  "Date_Closed" TEXT
);

CREATE TABLE "First_Notification_of_Loss" (
  "FNOL_ID" REAL,
  "Customer_ID" REAL,
  "Policy_ID" REAL,
  "Service_ID" REAL
);

CREATE TABLE "Claims" (
  "Claim_ID" REAL,
  "FNOL_ID" REAL,
  "Effective_Date" TEXT
);

CREATE TABLE "Settlements" (
  "Settlement_ID" REAL,
  "Claim_ID" REAL,
  "Effective_Date" TEXT,
  "Settlement_Amount" REAL
);
