CREATE TABLE "company" (
  "Company_ID" REAL,
  "Rank" REAL,
  "Company" TEXT,
  "Headquarters" TEXT,
  "Main_Industry" TEXT,
  "Sales_billion" REAL,
  "Profits_billion" REAL,
  "Assets_billion" REAL,
  "Market_Value" REAL
);

CREATE TABLE "gas_station" (
  "Station_ID" REAL,
  "Open_Year" REAL,
  "Location" TEXT,
  "Manager_Name" TEXT,
  "Vice_Manager_Name" TEXT,
  "Representative_Name" TEXT
);

CREATE TABLE "station_company" (
  "Station_ID" REAL,
  "Company_ID" REAL,
  "Rank_of_the_Year" REAL
);
