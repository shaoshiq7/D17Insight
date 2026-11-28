CREATE TABLE "Ref_Document_Types" (
  "Document_Type_Code" TEXT,
  "Document_Type_Name" TEXT,
  "Document_Type_Description" TEXT
);

CREATE TABLE "Ref_Budget_Codes" (
  "Budget_Type_Code" TEXT,
  "Budget_Type_Description" TEXT
);

CREATE TABLE "Projects" (
  "Project_ID" REAL,
  "Project_Details" TEXT
);

CREATE TABLE "Documents" (
  "Document_ID" REAL,
  "Document_Type_Code" TEXT,
  "Project_ID" REAL,
  "Document_Date" TEXT,
  "Document_Name" TEXT,
  "Document_Description" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Statements" (
  "Statement_ID" REAL,
  "Statement_Details" TEXT
);

CREATE TABLE "Documents_with_Expenses" (
  "Document_ID" REAL,
  "Budget_Type_Code" TEXT,
  "Document_Details" TEXT
);

CREATE TABLE "Accounts" (
  "Account_ID" REAL,
  "Statement_ID" REAL,
  "Account_Details" TEXT
);
