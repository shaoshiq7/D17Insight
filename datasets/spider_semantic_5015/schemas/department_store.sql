CREATE TABLE "Addresses" (
  "address_id" REAL,
  "address_details" TEXT
);

CREATE TABLE "Staff" (
  "staff_id" REAL,
  "staff_gender" TEXT,
  "staff_name" TEXT
);

CREATE TABLE "Suppliers" (
  "supplier_id" REAL,
  "supplier_name" TEXT,
  "supplier_phone" TEXT
);

CREATE TABLE "Department_Store_Chain" (
  "dept_store_chain_id" REAL,
  "dept_store_chain_name" TEXT
);

CREATE TABLE "Customers" (
  "customer_id" REAL,
  "payment_method_code" TEXT,
  "customer_code" TEXT,
  "customer_name" TEXT,
  "customer_address" TEXT,
  "customer_phone" TEXT,
  "customer_email" TEXT
);

CREATE TABLE "Products" (
  "product_id" REAL,
  "product_type_code" TEXT,
  "product_name" TEXT,
  "product_price" REAL
);

CREATE TABLE "Supplier_Addresses" (
  "supplier_id" REAL,
  "address_id" REAL,
  "date_from" TEXT,
  "date_to" TEXT
);

CREATE TABLE "Customer_Addresses" (
  "customer_id" REAL,
  "address_id" REAL,
  "date_from" TEXT,
  "date_to" TEXT
);

CREATE TABLE "Customer_Orders" (
  "order_id" REAL,
  "customer_id" REAL,
  "order_status_code" TEXT,
  "order_date" TEXT
);

CREATE TABLE "Department_Stores" (
  "dept_store_id" REAL,
  "dept_store_chain_id" REAL,
  "store_name" TEXT,
  "store_address" TEXT,
  "store_phone" TEXT,
  "store_email" TEXT
);

CREATE TABLE "Departments" (
  "department_id" REAL,
  "dept_store_id" REAL,
  "department_name" TEXT
);

CREATE TABLE "Order_Items" (
  "order_item_id" REAL,
  "order_id" REAL,
  "product_id" REAL
);

CREATE TABLE "Product_Suppliers" (
  "product_id" REAL,
  "supplier_id" REAL,
  "date_supplied_from" TEXT,
  "date_supplied_to" TEXT,
  "total_amount_purchased" TEXT,
  "total_value_purchased" REAL
);

CREATE TABLE "Staff_Department_Assignments" (
  "staff_id" REAL,
  "department_id" REAL,
  "date_assigned_from" TEXT,
  "job_title_code" TEXT,
  "date_assigned_to" TEXT
);
