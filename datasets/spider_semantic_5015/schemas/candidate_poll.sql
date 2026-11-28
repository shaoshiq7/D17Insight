CREATE TABLE "candidate" (
  "Candidate_ID" REAL,
  "People_ID" REAL,
  "Poll_Source" TEXT,
  "Date" TEXT,
  "Support_rate" REAL,
  "Consider_rate" REAL,
  "Oppose_rate" REAL,
  "Unsure_rate" REAL
);

CREATE TABLE "people" (
  "People_ID" REAL,
  "Sex" TEXT,
  "Name" TEXT,
  "Date_of_Birth" TEXT,
  "Height" REAL,
  "Weight" REAL
);
