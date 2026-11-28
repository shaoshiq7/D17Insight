CREATE TABLE "device" (
  "Device_ID" REAL,
  "Device" TEXT,
  "Carrier" TEXT,
  "Package_Version" TEXT,
  "Applications" TEXT,
  "Software_Platform" TEXT
);

CREATE TABLE "shop" (
  "Shop_ID" REAL,
  "Shop_Name" TEXT,
  "Location" TEXT,
  "Open_Date" TEXT,
  "Open_Year" REAL
);

CREATE TABLE "stock" (
  "Shop_ID" REAL,
  "Device_ID" REAL,
  "Quantity" REAL
);
