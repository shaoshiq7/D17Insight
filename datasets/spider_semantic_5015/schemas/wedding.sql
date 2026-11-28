CREATE TABLE "people" (
  "People_ID" REAL,
  "Name" TEXT,
  "Country" TEXT,
  "Is_Male" TEXT,
  "Age" REAL
);

CREATE TABLE "church" (
  "Church_ID" REAL,
  "Name" TEXT,
  "Organized_by" TEXT,
  "Open_Date" REAL,
  "Continuation_of" TEXT
);

CREATE TABLE "wedding" (
  "Church_ID" REAL,
  "Male_ID" REAL,
  "Female_ID" REAL,
  "Year" REAL
);
