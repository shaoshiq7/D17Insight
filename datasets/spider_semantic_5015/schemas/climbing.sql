CREATE TABLE "mountain" (
  "Mountain_ID" REAL,
  "Name" TEXT,
  "Height" REAL,
  "Prominence" REAL,
  "Range" TEXT,
  "Country" TEXT
);

CREATE TABLE "climber" (
  "Climber_ID" REAL,
  "Name" TEXT,
  "Country" TEXT,
  "Time" TEXT,
  "Points" REAL,
  "Mountain_ID" REAL
);
