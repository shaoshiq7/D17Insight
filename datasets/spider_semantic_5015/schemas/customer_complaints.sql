CREATE TABLE "Staff" (
  "staff_id" REAL,
  "gender" TEXT,
  "first_name" TEXT,
  "last_name" TEXT,
  "email_address" TEXT,
  "phone_number" TEXT
);

CREATE TABLE "Customers" (
  "customer_id" REAL,
  "customer_type_code" TEXT,
  "address_line_1" TEXT,
  "address_line_2" TEXT,
  "town_city" TEXT,
  "state" TEXT,
  "email_address" TEXT,
  "phone_number" TEXT
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "parent_product_id" REAL,
  "product_category_code" TEXT,
  "date_product_first_available" TEXT,
  "date_product_discontinued" TEXT,
  "product_name" TEXT,
  "product_description" TEXT,
  "product_price" REAL
);

CREATE TABLE "Complaints" (
  "complaint_id" REAL,
  "product_id" REAL,
  "customer_id" REAL,
  "complaint_outcome_code" TEXT,
  "complaint_status_code" TEXT,
  "complaint_type_code" TEXT,
  "date_complaint_raised" TEXT,
  "date_complaint_closed" TEXT,
  "staff_id" REAL
);
