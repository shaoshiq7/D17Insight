CREATE TABLE "airport" (
  "id" REAL,
  "City" TEXT,
  "Country" TEXT,
  "IATA" TEXT,
  "ICAO" TEXT,
  "name" TEXT
);

CREATE TABLE "operate_company" (
  "id" REAL,
  "name" TEXT,
  "Type" TEXT,
  "Principal_activities" TEXT,
  "Incorporated_in" TEXT,
  "Group_Equity_Shareholding" REAL
);

CREATE TABLE "flight" (
  "id" REAL,
  "Vehicle_Flight_number" TEXT,
  "Date" TEXT,
  "Pilot" TEXT,
  "Velocity" REAL,
  "Altitude" REAL,
  "airport_id" REAL,
  "company_id" REAL
);
