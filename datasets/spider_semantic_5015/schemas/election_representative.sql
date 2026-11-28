CREATE TABLE "election" (
  "Election_ID" REAL,
  "Representative_ID" REAL,
  "Date" TEXT,
  "Votes" REAL,
  "Vote_Percent" REAL,
  "Seats" REAL,
  "Place" REAL
);

CREATE TABLE "representative" (
  "Representative_ID" REAL,
  "Name" TEXT,
  "State" TEXT,
  "Party" TEXT,
  "Lifespan" TEXT
);
