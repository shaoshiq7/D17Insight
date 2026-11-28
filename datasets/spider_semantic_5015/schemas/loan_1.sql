CREATE TABLE "bank" (
  "branch_ID" REAL,
  "bname" TEXT,
  "no_of_customers" REAL,
  "city" TEXT,
  "state" TEXT
);

CREATE TABLE "customer" (
  "cust_ID" TEXT,
  "cust_name" TEXT,
  "acc_type" TEXT,
  "acc_bal" REAL,
  "no_of_loans" REAL,
  "credit_score" REAL,
  "branch_ID" REAL,
  "state" TEXT
);

CREATE TABLE "loan" (
  "loan_ID" TEXT,
  "loan_type" TEXT,
  "cust_ID" TEXT,
  "branch_ID" TEXT,
  "amount" REAL
);
