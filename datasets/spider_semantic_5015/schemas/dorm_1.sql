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

CREATE TABLE "Dorm" (
  "dormid" REAL,
  "dorm_name" TEXT,
  "student_capacity" REAL,
  "gender" TEXT
);

CREATE TABLE "Dorm_amenity" (
  "amenid" REAL,
  "amenity_name" TEXT
);

CREATE TABLE "Has_amenity" (
  "dormid" REAL,
  "amenid" REAL
);

CREATE TABLE "Lives_in" (
  "stuid" REAL,
  "dormid" REAL,
  "room_number" REAL
);
