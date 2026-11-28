CREATE TABLE "mission" (
  "Mission_ID" REAL,
  "Ship_ID" REAL,
  "Code" TEXT,
  "Launched_Year" REAL,
  "Location" TEXT,
  "Speed_knots" REAL,
  "Fate" TEXT
);

CREATE TABLE "ship" (
  "Ship_ID" REAL,
  "Name" TEXT,
  "Type" TEXT,
  "Nationality" TEXT,
  "Tonnage" REAL
);
