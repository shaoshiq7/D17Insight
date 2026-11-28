CREATE TABLE "Student" (
  "StuID" REAL,
  "LName" TEXT,
  "Fname" TEXT,
  "Age" REAL,
  "Sex" TEXT,
  "Major" REAL,
  "Advisor" REAL,
  "city_code" TEXT
);

CREATE TABLE "Restaurant" (
  "ResID" REAL,
  "ResName" TEXT,
  "Address" TEXT,
  "Rating" REAL
);

CREATE TABLE "Type_Of_Restaurant" (
  "ResID" REAL,
  "ResTypeID" REAL
);

CREATE TABLE "Restaurant_Type" (
  "ResTypeID" REAL,
  "ResTypeName" TEXT,
  "ResTypeDescription" TEXT
);

CREATE TABLE "Visits_Restaurant" (
  "StuID" REAL,
  "ResID" REAL,
  "Time" TEXT,
  "Spent" REAL
);
