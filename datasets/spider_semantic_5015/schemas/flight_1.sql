CREATE TABLE "flight" (
  "flno" REAL,
  "origin" TEXT,
  "destination" TEXT,
  "distance" REAL,
  "departure_date" TEXT,
  "arrival_date" TEXT,
  "price" REAL,
  "aid" REAL
);

CREATE TABLE "aircraft" (
  "aid" REAL,
  "name" TEXT,
  "distance" REAL
);

CREATE TABLE "employee" (
  "eid" REAL,
  "name" TEXT,
  "salary" REAL
);

CREATE TABLE "certificate" (
  "eid" REAL,
  "aid" REAL
);
