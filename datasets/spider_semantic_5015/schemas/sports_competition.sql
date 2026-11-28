CREATE TABLE "club" (
  "Club_ID" REAL,
  "name" TEXT,
  "Region" TEXT,
  "Start_year" TEXT
);

CREATE TABLE "club_rank" (
  "Rank" REAL,
  "Club_ID" REAL,
  "Gold" REAL,
  "Silver" REAL,
  "Bronze" REAL,
  "Total" REAL
);

CREATE TABLE "player" (
  "Player_ID" REAL,
  "name" TEXT,
  "Position" TEXT,
  "Club_ID" REAL,
  "Apps" REAL,
  "Tries" REAL,
  "Goals" TEXT,
  "Points" REAL
);

CREATE TABLE "competition" (
  "Competition_ID" REAL,
  "Year" REAL,
  "Competition_type" TEXT,
  "Country" TEXT
);

CREATE TABLE "competition_result" (
  "Competition_ID" REAL,
  "Club_ID_1" REAL,
  "Club_ID_2" REAL,
  "Score" TEXT
);
