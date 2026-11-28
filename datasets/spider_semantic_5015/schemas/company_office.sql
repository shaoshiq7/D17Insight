CREATE TABLE "buildings" (
  "id" REAL,
  "name" TEXT,
  "City" TEXT,
  "Height" REAL,
  "Stories" REAL,
  "Status" TEXT
);

CREATE TABLE "Companies" (
  "id" REAL,
  "name" TEXT,
  "Headquarters" TEXT,
  "Industry" TEXT,
  "Sales_billion" REAL,
  "Profits_billion" REAL,
  "Assets_billion" REAL,
  "Market_Value_billion" TEXT
);

CREATE TABLE "Office_locations" (
  "building_id" REAL,
  "company_id" REAL,
  "move_in_year" REAL
);
