CREATE TABLE "railway" (
  "Railway_ID" REAL,
  "Railway" TEXT,
  "Builder" TEXT,
  "Built" TEXT,
  "Wheels" TEXT,
  "Location" TEXT,
  "ObjectNumber" TEXT
);

CREATE TABLE "train" (
  "Train_ID" REAL,
  "Train_Num" TEXT,
  "Name" TEXT,
  "From" TEXT,
  "Arrival" TEXT,
  "Railway_ID" REAL
);

CREATE TABLE "manager" (
  "Manager_ID" REAL,
  "Name" TEXT,
  "Country" TEXT,
  "Working_year_starts" TEXT,
  "Age" REAL,
  "Level" REAL
);

CREATE TABLE "railway_manage" (
  "Railway_ID" REAL,
  "Manager_ID" REAL,
  "From_Year" TEXT
);
