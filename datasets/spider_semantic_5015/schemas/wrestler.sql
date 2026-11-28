CREATE TABLE "wrestler" (
  "Wrestler_ID" REAL,
  "Name" TEXT,
  "Reign" TEXT,
  "Days_held" TEXT,
  "Location" TEXT,
  "Event" TEXT
);

CREATE TABLE "Elimination" (
  "Elimination_ID" TEXT,
  "Wrestler_ID" TEXT,
  "Team" TEXT,
  "Eliminated_By" TEXT,
  "Elimination_Move" TEXT,
  "Time" TEXT
);
