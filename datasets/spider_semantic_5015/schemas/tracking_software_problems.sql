CREATE TABLE "Problem_Category_Codes" (
  "problem_category_code" TEXT,
  "problem_category_description" TEXT
);

CREATE TABLE "Problem_Log" (
  "problem_log_id" REAL,
  "assigned_to_staff_id" REAL,
  "problem_id" REAL,
  "problem_category_code" TEXT,
  "problem_status_code" TEXT,
  "log_entry_date" TEXT,
  "log_entry_description" TEXT,
  "log_entry_fix" TEXT,
  "other_log_details" TEXT
);

CREATE TABLE "Problem_Status_Codes" (
  "problem_status_code" TEXT,
  "problem_status_description" TEXT
);

CREATE TABLE "Product" (
  "product_id" REAL,
  "product_name" TEXT,
  "product_details" TEXT
);

CREATE TABLE "Staff" (
  "staff_id" REAL,
  "staff_first_name" TEXT,
  "staff_last_name" TEXT,
  "other_staff_details" TEXT
);

CREATE TABLE "Problems" (
  "problem_id" REAL,
  "product_id" REAL,
  "closure_authorised_by_staff_id" REAL,
  "reported_by_staff_id" REAL,
  "date_problem_reported" TEXT,
  "date_problem_closed" TEXT,
  "problem_description" TEXT,
  "other_problem_details" TEXT
);
