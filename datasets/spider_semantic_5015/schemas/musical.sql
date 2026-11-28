CREATE TABLE "musical" (
  "Musical_ID" REAL,
  "Name" TEXT,
  "Year" REAL,
  "Award" TEXT,
  "Category" TEXT,
  "Nominee" TEXT,
  "Result" TEXT
);

CREATE TABLE "actor" (
  "Actor_ID" REAL,
  "Name" TEXT,
  "Musical_ID" REAL,
  "Character" TEXT,
  "Duration" TEXT,
  "age" REAL
);
