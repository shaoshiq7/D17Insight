CREATE TABLE "country" (
  "Country_id" REAL,
  "Country_name" TEXT,
  "Capital" TEXT,
  "Official_native_language" TEXT
);

CREATE TABLE "team" (
  "Team_id" REAL,
  "Name" TEXT
);

CREATE TABLE "match_season" (
  "Season" REAL,
  "Player" TEXT,
  "Position" TEXT,
  "Country" REAL,
  "Team" REAL,
  "Draft_Pick_Number" REAL,
  "Draft_Class" TEXT,
  "College" TEXT
);

CREATE TABLE "player" (
  "Player_ID" REAL,
  "Player" TEXT,
  "Years_Played" TEXT,
  "Total_WL" TEXT,
  "Singles_WL" TEXT,
  "Doubles_WL" TEXT,
  "Team" REAL
);
