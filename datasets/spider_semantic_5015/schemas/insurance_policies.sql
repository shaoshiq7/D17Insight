CREATE TABLE "Customers" (
  "Customer_ID" REAL,
  "Customer_Details" TEXT
);

CREATE TABLE "Customer_Policies" (
  "Policy_ID" REAL,
  "Customer_ID" REAL,
  "Policy_Type_Code" TEXT,
  "Start_Date" TEXT,
  "End_Date" TEXT
);

CREATE TABLE "Claims" (
  "Claim_ID" REAL,
  "Policy_ID" REAL,
  "Date_Claim_Made" TEXT,
  "Date_Claim_Settled" TEXT,
  "Amount_Claimed" REAL,
  "Amount_Settled" REAL
);

CREATE TABLE "Settlements" (
  "Settlement_ID" REAL,
  "Claim_ID" REAL,
  "Date_Claim_Made" TEXT,
  "Date_Claim_Settled" TEXT,
  "Amount_Claimed" REAL,
  "Amount_Settled" REAL,
  "Customer_Policy_ID" REAL
);

CREATE TABLE "Payments" (
  "Payment_ID" REAL,
  "Settlement_ID" REAL,
  "Payment_Method_Code" TEXT,
  "Date_Payment_Made" TEXT,
  "Amount_Payment" REAL
);
