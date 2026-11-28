CREATE TABLE "Activity" (
  "actid" REAL,
  "activity_name" TEXT
);

CREATE TABLE "Participates_in" (
  "stuid" REAL,
  "actid" REAL
);

CREATE TABLE "Faculty_Participates_in" (
  "FacID" REAL,
  "actid" REAL
);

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

CREATE TABLE "Faculty" (
  "FacID" REAL,
  "Lname" TEXT,
  "Fname" TEXT,
  "Rank" TEXT,
  "Sex" TEXT,
  "Phone" REAL,
  "Room" TEXT,
  "Building" TEXT
);
