CREATE TABLE "workshop" (
  "Workshop_ID" REAL,
  "Date" TEXT,
  "Venue" TEXT,
  "Name" TEXT
);

CREATE TABLE "submission" (
  "Submission_ID" REAL,
  "Scores" REAL,
  "Author" TEXT,
  "College" TEXT
);

CREATE TABLE "Acceptance" (
  "Submission_ID" REAL,
  "Workshop_ID" REAL,
  "Result" TEXT
);
