CREATE TABLE "repair" (
  "repair_ID" REAL,
  "name" TEXT,
  "Launch_Date" TEXT,
  "Notes" TEXT
);

CREATE TABLE "machine" (
  "Machine_ID" REAL,
  "Making_Year" REAL,
  "Class" TEXT,
  "Team" TEXT,
  "Machine_series" TEXT,
  "value_points" REAL,
  "quality_rank" REAL
);

CREATE TABLE "technician" (
  "technician_id" REAL,
  "Name" TEXT,
  "Team" TEXT,
  "Starting_Year" REAL,
  "Age" REAL
);

CREATE TABLE "repair_assignment" (
  "technician_id" REAL,
  "repair_ID" REAL,
  "Machine_ID" REAL
);
