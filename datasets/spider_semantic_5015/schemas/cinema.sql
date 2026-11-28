CREATE TABLE "film" (
  "Film_ID" REAL,
  "Rank_in_series" REAL,
  "Number_in_season" REAL,
  "Title" TEXT,
  "Directed_by" TEXT,
  "Original_air_date" TEXT,
  "Production_code" TEXT
);

CREATE TABLE "cinema" (
  "Cinema_ID" REAL,
  "Name" TEXT,
  "Openning_year" REAL,
  "Capacity" REAL,
  "Location" TEXT
);

CREATE TABLE "schedule" (
  "Cinema_ID" REAL,
  "Film_ID" REAL,
  "Date" TEXT,
  "Show_times_per_day" REAL,
  "Price" REAL
);
