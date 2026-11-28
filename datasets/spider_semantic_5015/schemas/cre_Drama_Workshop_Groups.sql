CREATE TABLE "Ref_Payment_Methods" (
  "payment_method_code" TEXT,
  "payment_method_description" TEXT
);

CREATE TABLE "Ref_Service_Types" (
  "Service_Type_Code" TEXT,
  "Parent_Service_Type_Code" TEXT,
  "Service_Type_Description" TEXT
);

CREATE TABLE "Addresses" (
  "Address_ID" TEXT,
  "Line_1" TEXT,
  "Line_2" TEXT,
  "City_Town" TEXT,
  "State_County" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Products" (
  "Product_ID" TEXT,
  "Product_Name" TEXT,
  "Product_Price" REAL,
  "Product_Description" TEXT,
  "Other_Product_Service_Details" TEXT
);

CREATE TABLE "Marketing_Regions" (
  "Marketing_Region_Code" TEXT,
  "Marketing_Region_Name" TEXT,
  "Marketing_Region_Descriptrion" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Clients" (
  "Client_ID" REAL,
  "Address_ID" REAL,
  "Customer_Email_Address" TEXT,
  "Customer_Name" TEXT,
  "Customer_Phone" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Drama_Workshop_Groups" (
  "Workshop_Group_ID" REAL,
  "Address_ID" REAL,
  "Currency_Code" TEXT,
  "Marketing_Region_Code" TEXT,
  "Store_Name" TEXT,
  "Store_Phone" TEXT,
  "Store_Email_Address" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Performers" (
  "Performer_ID" REAL,
  "Address_ID" REAL,
  "Customer_Name" TEXT,
  "Customer_Phone" TEXT,
  "Customer_Email_Address" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Customers" (
  "Customer_ID" TEXT,
  "Address_ID" REAL,
  "Customer_Name" TEXT,
  "Customer_Phone" TEXT,
  "Customer_Email_Address" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Stores" (
  "Store_ID" TEXT,
  "Address_ID" REAL,
  "Marketing_Region_Code" TEXT,
  "Store_Name" TEXT,
  "Store_Phone" TEXT,
  "Store_Email_Address" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Bookings" (
  "Booking_ID" REAL,
  "Customer_ID" REAL,
  "Workshop_Group_ID" TEXT,
  "Status_Code" TEXT,
  "Store_ID" REAL,
  "Order_Date" TEXT,
  "Planned_Delivery_Date" TEXT,
  "Actual_Delivery_Date" TEXT,
  "Other_Order_Details" TEXT
);

CREATE TABLE "Performers_in_Bookings" (
  "Order_ID" REAL,
  "Performer_ID" REAL
);

CREATE TABLE "Customer_Orders" (
  "Order_ID" REAL,
  "Customer_ID" REAL,
  "Store_ID" REAL,
  "Order_Date" TEXT,
  "Planned_Delivery_Date" TEXT,
  "Actual_Delivery_Date" TEXT,
  "Other_Order_Details" TEXT
);

CREATE TABLE "Order_Items" (
  "Order_Item_ID" REAL,
  "Order_ID" REAL,
  "Product_ID" REAL,
  "Order_Quantity" TEXT,
  "Other_Item_Details" TEXT
);

CREATE TABLE "Invoices" (
  "Invoice_ID" REAL,
  "Order_ID" REAL,
  "payment_method_code" TEXT,
  "Product_ID" REAL,
  "Order_Quantity" TEXT,
  "Other_Item_Details" TEXT,
  "Order_Item_ID" REAL
);

CREATE TABLE "Services" (
  "Service_ID" REAL,
  "Service_Type_Code" TEXT,
  "Workshop_Group_ID" REAL,
  "Product_Description" TEXT,
  "Product_Name" TEXT,
  "Product_Price" REAL,
  "Other_Product_Service_Details" TEXT
);

CREATE TABLE "Bookings_Services" (
  "Order_ID" REAL,
  "Product_ID" REAL
);

CREATE TABLE "Invoice_Items" (
  "Invoice_Item_ID" REAL,
  "Invoice_ID" REAL,
  "Order_ID" REAL,
  "Order_Item_ID" REAL,
  "Product_ID" REAL,
  "Order_Quantity" REAL,
  "Other_Item_Details" TEXT
);
