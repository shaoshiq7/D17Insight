CREATE TABLE "Document_Types" (
  "document_type_code" TEXT,
  "document_description" TEXT
);

CREATE TABLE "Documents" (
  "document_id" REAL,
  "document_type_code" TEXT,
  "grant_id" REAL,
  "sent_date" TEXT,
  "response_received_date" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Grants" (
  "grant_id" REAL,
  "organisation_id" REAL,
  "grant_amount" REAL,
  "grant_start_date" TEXT,
  "grant_end_date" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Organisation_Types" (
  "organisation_type" TEXT,
  "organisation_type_description" TEXT
);

CREATE TABLE "Organisations" (
  "organisation_id" REAL,
  "organisation_type" TEXT,
  "organisation_details" TEXT
);

CREATE TABLE "Project_Outcomes" (
  "project_id" REAL,
  "outcome_code" TEXT,
  "outcome_details" TEXT
);

CREATE TABLE "Project_Staff" (
  "staff_id" REAL,
  "project_id" REAL,
  "role_code" TEXT,
  "date_from" TEXT,
  "date_to" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Projects" (
  "project_id" REAL,
  "organisation_id" REAL,
  "project_details" TEXT
);

CREATE TABLE "Research_Outcomes" (
  "outcome_code" TEXT,
  "outcome_description" TEXT
);

CREATE TABLE "Research_Staff" (
  "staff_id" REAL,
  "employer_organisation_id" REAL,
  "staff_details" TEXT
);

CREATE TABLE "Staff_Roles" (
  "role_code" TEXT,
  "role_description" TEXT
);

CREATE TABLE "Tasks" (
  "task_id" REAL,
  "project_id" REAL,
  "task_details" TEXT,
  "eg Agree Objectives" TEXT
);
