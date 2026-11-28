CREATE TABLE "Scientists" (
  "SSN" REAL,
  "Name" TEXT
);

CREATE TABLE "Projects" (
  "Code" TEXT,
  "Name" TEXT,
  "Hours" REAL
);

CREATE TABLE "AssignedTo" (
  "Scientist" REAL,
  "Project" TEXT
);
