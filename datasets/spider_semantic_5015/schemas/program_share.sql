CREATE TABLE "program" (
  "Program_ID" REAL,
  "Name" TEXT,
  "Origin" TEXT,
  "Launch" REAL,
  "Owner" TEXT
);

CREATE TABLE "channel" (
  "Channel_ID" REAL,
  "Name" TEXT,
  "Owner" TEXT,
  "Share_in_percent" REAL,
  "Rating_in_percent" REAL
);

CREATE TABLE "broadcast" (
  "Channel_ID" REAL,
  "Program_ID" REAL,
  "Time_of_day" TEXT
);

CREATE TABLE "broadcast_share" (
  "Channel_ID" REAL,
  "Program_ID" REAL,
  "Date" TEXT,
  "Share_in_percent" REAL
);
