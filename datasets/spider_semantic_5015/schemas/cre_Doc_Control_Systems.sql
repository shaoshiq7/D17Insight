CREATE TABLE "Ref_Document_Types" (
  "document_type_code" TEXT,
  "document_type_description" TEXT
);

CREATE TABLE "Roles" (
  "role_code" TEXT,
  "role_description" TEXT
);

CREATE TABLE "Addresses" (
  "address_id" REAL,
  "address_details" TEXT
);

CREATE TABLE "Ref_Document_Status" (
  "document_status_code" TEXT,
  "document_status_description" TEXT
);

CREATE TABLE "Ref_Shipping_Agents" (
  "shipping_agent_code" TEXT,
  "shipping_agent_name" TEXT,
  "shipping_agent_description" TEXT
);

CREATE TABLE "Documents" (
  "document_id" REAL,
  "document_status_code" TEXT,
  "document_type_code" TEXT,
  "shipping_agent_code" TEXT,
  "receipt_date" TEXT,
  "receipt_number" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Employees" (
  "employee_id" REAL,
  "role_code" TEXT,
  "employee_name" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Document_Drafts" (
  "document_id" REAL,
  "draft_number" REAL,
  "draft_details" TEXT
);

CREATE TABLE "Draft_Copies" (
  "document_id" REAL,
  "draft_number" REAL,
  "copy_number" REAL
);

CREATE TABLE "Circulation_History" (
  "document_id" REAL,
  "draft_number" REAL,
  "copy_number" REAL,
  "employee_id" REAL
);

CREATE TABLE "Documents_Mailed" (
  "document_id" REAL,
  "mailed_to_address_id" REAL,
  "mailing_date" TEXT
);
