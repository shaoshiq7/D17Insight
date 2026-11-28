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

CREATE TABLE "Department" (
  "DNO" REAL,
  "Division" TEXT,
  "DName" TEXT,
  "Room" TEXT,
  "Building" TEXT,
  "DPhone" REAL
);

CREATE TABLE "Member_of" (
  "FacID" REAL,
  "DNO" REAL,
  "Appt_Type" TEXT
);

CREATE TABLE "Course" (
  "CID" TEXT,
  "CName" TEXT,
  "Credits" REAL,
  "Instructor" REAL,
  "Days" TEXT,
  "Hours" TEXT,
  "DNO" REAL
);

CREATE TABLE "Minor_in" (
  "StuID" REAL,
  "DNO" REAL
);

CREATE TABLE "Enrolled_in" (
  "StuID" REAL,
  "CID" TEXT,
  "Grade" TEXT
);

CREATE TABLE "Gradeconversion" (
  "lettergrade" TEXT,
  "gradepoint" REAL
);
