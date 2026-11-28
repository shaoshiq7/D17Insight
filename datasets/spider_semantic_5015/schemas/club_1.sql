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

CREATE TABLE "Club" (
  "ClubID" REAL,
  "ClubName" TEXT,
  "ClubDesc" TEXT,
  "ClubLocation" TEXT
);

CREATE TABLE "Member_of_club" (
  "StuID" REAL,
  "ClubID" REAL,
  "Position" TEXT
);
