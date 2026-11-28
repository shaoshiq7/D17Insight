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

CREATE TABLE "Voting_record" (
  "StuID" REAL,
  "Registration_Date" TEXT,
  "Election_Cycle" TEXT,
  "President_Vote" REAL,
  "Vice_President_Vote" REAL,
  "Secretary_Vote" REAL,
  "Treasurer_Vote" REAL,
  "Class_President_Vote" REAL,
  "Class_Senator_Vote" REAL
);
