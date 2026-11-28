CREATE TABLE "Third_Party_Companies" (
  "company_id" REAL,
  "company_type" TEXT,
  "company_name" TEXT,
  "company_address" TEXT,
  "other_company_details" TEXT
);

CREATE TABLE "Maintenance_Contracts" (
  "maintenance_contract_id" REAL,
  "maintenance_contract_company_id" REAL,
  "contract_start_date" TEXT,
  "contract_end_date" TEXT,
  "other_contract_details" TEXT
);

CREATE TABLE "Parts" (
  "part_id" REAL,
  "part_name" TEXT,
  "chargeable_yn" TEXT,
  "chargeable_amount" TEXT,
  "other_part_details" TEXT
);

CREATE TABLE "Skills" (
  "skill_id" REAL,
  "skill_code" TEXT,
  "skill_description" TEXT
);

CREATE TABLE "Staff" (
  "staff_id" REAL,
  "staff_name" TEXT,
  "gender" TEXT,
  "other_staff_details" TEXT
);

CREATE TABLE "Assets" (
  "asset_id" REAL,
  "maintenance_contract_id" REAL,
  "supplier_company_id" REAL,
  "asset_details" TEXT,
  "asset_make" TEXT,
  "asset_model" TEXT,
  "asset_acquired_date" TEXT,
  "asset_disposed_date" TEXT,
  "other_asset_details" TEXT
);

CREATE TABLE "Asset_Parts" (
  "asset_id" REAL,
  "part_id" REAL
);

CREATE TABLE "Maintenance_Engineers" (
  "engineer_id" REAL,
  "company_id" REAL,
  "first_name" TEXT,
  "last_name" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Engineer_Skills" (
  "engineer_id" REAL,
  "skill_id" REAL
);

CREATE TABLE "Fault_Log" (
  "fault_log_entry_id" REAL,
  "asset_id" REAL,
  "recorded_by_staff_id" REAL,
  "fault_log_entry_datetime" TEXT,
  "fault_description" TEXT,
  "other_fault_details" TEXT
);

CREATE TABLE "Engineer_Visits" (
  "engineer_visit_id" REAL,
  "contact_staff_id" REAL,
  "engineer_id" REAL,
  "fault_log_entry_id" REAL,
  "fault_status" TEXT,
  "visit_start_datetime" TEXT,
  "visit_end_datetime" TEXT,
  "other_visit_details" TEXT
);

CREATE TABLE "Part_Faults" (
  "part_fault_id" REAL,
  "part_id" REAL,
  "fault_short_name" TEXT,
  "fault_description" TEXT,
  "other_fault_details" TEXT
);

CREATE TABLE "Fault_Log_Parts" (
  "fault_log_entry_id" REAL,
  "part_fault_id" REAL,
  "fault_status" TEXT
);

CREATE TABLE "Skills_Required_To_Fix" (
  "part_fault_id" REAL,
  "skill_id" REAL
);
