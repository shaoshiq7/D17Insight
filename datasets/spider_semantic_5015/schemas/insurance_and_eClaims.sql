CREATE TABLE "Customers" (
  "Customer_ID" REAL,
  "Customer_Details" TEXT
);

CREATE TABLE "Staff" (
  "Staff_ID" REAL,
  "Staff_Details" TEXT
);

CREATE TABLE "Policies" (
  "Policy_ID" REAL,
  "Customer_ID" REAL,
  "Policy_Type_Code" TEXT,
  "Start_Date" TEXT,
  "End_Date" TEXT
);

CREATE TABLE "Claim_Headers" (
  "Claim_Header_ID" REAL,
  "Claim_Status_Code" TEXT,
  "Claim_Type_Code" TEXT,
  "Policy_ID" REAL,
  "Date_of_Claim" TEXT,
  "Date_of_Settlement" TEXT,
  "Amount_Claimed" REAL,
  "Amount_Piad" REAL
);

CREATE TABLE "Claims_Documents" (
  "Claim_ID" REAL,
  "Document_Type_Code" TEXT,
  "Created_by_Staff_ID" REAL,
  "Created_Date" REAL
);

CREATE TABLE "Claims_Processing_Stages" (
  "Claim_Stage_ID" REAL,
  "Next_Claim_Stage_ID" REAL,
  "Claim_Status_Name" TEXT,
  "Claim_Status_Description" TEXT
);

CREATE TABLE "Claims_Processing" (
  "Claim_Processing_ID" REAL,
  "Claim_ID" REAL,
  "Claim_Outcome_Code" TEXT,
  "Claim_Stage_ID" REAL,
  "Staff_ID" REAL
);
