CREATE TABLE "city" (
  "City_ID" REAL,
  "City" TEXT,
  "Hanzi" TEXT,
  "Hanyu_Pinyin" TEXT,
  "Regional_Population" REAL,
  "GDP" REAL
);

CREATE TABLE "match" (
  "Match_ID" REAL,
  "Date" TEXT,
  "Venue" TEXT,
  "Score" TEXT,
  "Result" TEXT,
  "Competition" TEXT
);

CREATE TABLE "temperature" (
  "City_ID" REAL,
  "Jan" REAL,
  "Feb" REAL,
  "Mar" REAL,
  "Apr" REAL,
  "Jun" REAL,
  "Jul" REAL,
  "Aug" REAL,
  "Sep" REAL,
  "Oct" REAL,
  "Nov" REAL,
  "Dec" REAL
);

CREATE TABLE "hosting_city" (
  "Year" REAL,
  "Match_ID" REAL,
  "Host_City" TEXT
);
