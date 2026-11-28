CREATE TABLE "Campuses" (
  "Id" REAL,
  "Campus" TEXT,
  "Location" TEXT,
  "County" TEXT,
  "Year" REAL
);

CREATE TABLE "csu_fees" (
  "Campus" REAL,
  "Year" REAL,
  "CampusFee" REAL
);

CREATE TABLE "degrees" (
  "Year" REAL,
  "Campus" REAL,
  "Degrees" REAL
);

CREATE TABLE "discipline_enrollments" (
  "Campus" REAL,
  "Discipline" REAL,
  "Year" REAL,
  "Undergraduate" REAL,
  "Graduate" REAL
);

CREATE TABLE "enrollments" (
  "Campus" REAL,
  "Year" REAL,
  "TotalEnrollment_AY" REAL,
  "FTE_AY" REAL
);

CREATE TABLE "faculty" (
  "Campus" REAL,
  "Year" REAL,
  "Faculty" REAL
);
