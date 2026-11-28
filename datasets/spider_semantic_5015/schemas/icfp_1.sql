CREATE TABLE "Inst" (
  "instID" REAL,
  "name" TEXT,
  "country" TEXT
);

CREATE TABLE "Authors" (
  "authID" REAL,
  "lname" TEXT,
  "fname" TEXT
);

CREATE TABLE "Papers" (
  "paperID" REAL,
  "title" TEXT
);

CREATE TABLE "Authorship" (
  "authID" REAL,
  "instID" REAL,
  "paperID" REAL,
  "authOrder" REAL
);
