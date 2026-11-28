CREATE TABLE "perpetrator" (
  "Perpetrator_ID" REAL,
  "People_ID" REAL,
  "Date" TEXT,
  "Year" REAL,
  "Location" TEXT,
  "Country" TEXT,
  "Killed" REAL,
  "Injured" REAL
);

CREATE TABLE "people" (
  "People_ID" REAL,
  "Name" TEXT,
  "Height" REAL,
  "Weight" REAL,
  "Home Town" TEXT
);
