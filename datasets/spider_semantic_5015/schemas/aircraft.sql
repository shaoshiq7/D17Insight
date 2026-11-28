CREATE TABLE "pilot" (
  "Pilot_Id" REAL,
  "Name" TEXT,
  "Age" REAL
);

CREATE TABLE "aircraft" (
  "Aircraft_ID" REAL,
  "Aircraft" TEXT,
  "Description" TEXT,
  "Max_Gross_Weight" TEXT,
  "Total_disk_area" TEXT,
  "Max_disk_Loading" TEXT
);

CREATE TABLE "match" (
  "Round" REAL,
  "Location" TEXT,
  "Country" TEXT,
  "Date" TEXT,
  "Fastest_Qualifying" TEXT,
  "Winning_Pilot" TEXT,
  "Winning_Aircraft" TEXT
);

CREATE TABLE "airport" (
  "Airport_ID" REAL,
  "Airport_Name" TEXT,
  "Total_Passengers" REAL,
  "%_Change_2007" TEXT,
  "International_Passengers" REAL,
  "Domestic_Passengers" REAL,
  "Transit_Passengers" REAL,
  "Aircraft_Movements" REAL,
  "Freight_Metric_Tonnes" REAL
);

CREATE TABLE "airport_aircraft" (
  "ID" REAL,
  "Airport_ID" REAL,
  "Aircraft_ID" REAL
);
