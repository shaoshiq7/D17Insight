CREATE TABLE "Addresses" (
  "address_id" REAL,
  "line_1_number_building" TEXT,
  "city" TEXT,
  "zip_postcode" TEXT,
  "state_province_county" TEXT,
  "country" TEXT
);

CREATE TABLE "Staff" (
  "staff_id" REAL,
  "staff_address_id" REAL,
  "nickname" TEXT,
  "first_name" TEXT,
  "middle_name" TEXT,
  "last_name" TEXT,
  "date_of_birth" TEXT,
  "date_joined_staff" TEXT,
  "date_left_staff" TEXT
);

CREATE TABLE "Vehicles" (
  "vehicle_id" REAL,
  "vehicle_details" TEXT
);

CREATE TABLE "Customers" (
  "customer_id" REAL,
  "customer_address_id" REAL,
  "customer_status_code" TEXT,
  "date_became_customer" TEXT,
  "date_of_birth" TEXT,
  "first_name" TEXT,
  "last_name" TEXT,
  "amount_outstanding" REAL,
  "email_address" TEXT,
  "phone_number" TEXT,
  "cell_mobile_phone_number" TEXT
);

CREATE TABLE "Customer_Payments" (
  "customer_id" REAL,
  "datetime_payment" TEXT,
  "payment_method_code" TEXT,
  "amount_payment" REAL
);

CREATE TABLE "Lessons" (
  "lesson_id" REAL,
  "customer_id" REAL,
  "lesson_status_code" TEXT,
  "staff_id" REAL,
  "vehicle_id" REAL,
  "lesson_date" TEXT,
  "lesson_time" TEXT,
  "price" REAL
);
