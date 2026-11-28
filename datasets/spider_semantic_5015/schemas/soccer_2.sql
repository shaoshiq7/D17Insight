CREATE TABLE "College" (
  "cName" TEXT,
  "state" TEXT,
  "enr" REAL
);

CREATE TABLE "Player" (
  "pID" REAL,
  "pName" TEXT,
  "yCard" TEXT,
  "HS" REAL
);

CREATE TABLE "Tryout" (
  "pID" REAL,
  "cName" TEXT,
  "pPos" TEXT,
  "decision" TEXT
);
