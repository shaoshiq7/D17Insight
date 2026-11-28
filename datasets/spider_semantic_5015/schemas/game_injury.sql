CREATE TABLE "stadium" (
  "id" REAL,
  "name" TEXT,
  "Home_Games" REAL,
  "Average_Attendance" REAL,
  "Total_Attendance" REAL,
  "Capacity_Percentage" REAL
);

CREATE TABLE "game" (
  "stadium_id" REAL,
  "id" REAL,
  "Season" REAL,
  "Date" TEXT,
  "Home_team" TEXT,
  "Away_team" TEXT,
  "Score" TEXT,
  "Competition" TEXT
);

CREATE TABLE "injury_accident" (
  "game_id" REAL,
  "id" REAL,
  "Player" TEXT,
  "Injury" TEXT,
  "Number_of_matches" TEXT,
  "Source" TEXT
);
