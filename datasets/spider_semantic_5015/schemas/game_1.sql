CREATE TABLE "Student" (
  "StuID" REAL,
  "LName" TEXT,
  "Fname" TEXT,
  "Age" REAL,
  "Sex" TEXT,
  "Major" REAL,
  "Advisor" REAL,
  "city_code" TEXT
);

CREATE TABLE "Video_Games" (
  "GameID" REAL,
  "GName" TEXT,
  "GType" TEXT
);

CREATE TABLE "Plays_Games" (
  "StuID" REAL,
  "GameID" REAL,
  "Hours_Played" REAL
);

CREATE TABLE "SportsInfo" (
  "StuID" REAL,
  "SportName" TEXT,
  "HoursPerWeek" REAL,
  "GamesPlayed" REAL,
  "OnScholarship" TEXT
);
