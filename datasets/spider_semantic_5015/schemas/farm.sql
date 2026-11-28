CREATE TABLE "city" (
  "City_ID" REAL,
  "Official_Name" TEXT,
  "Status" TEXT,
  "Area_km_2" REAL,
  "Population" REAL,
  "Census_Ranking" TEXT
);

CREATE TABLE "farm" (
  "Farm_ID" REAL,
  "Year" REAL,
  "Total_Horses" REAL,
  "Working_Horses" REAL,
  "Total_Cattle" REAL,
  "Oxen" REAL,
  "Bulls" REAL,
  "Cows" REAL,
  "Pigs" REAL,
  "Sheep_and_Goats" REAL
);

CREATE TABLE "farm_competition" (
  "Competition_ID" REAL,
  "Year" REAL,
  "Theme" TEXT,
  "Host_city_ID" REAL,
  "Hosts" TEXT
);

CREATE TABLE "competition_record" (
  "Competition_ID" REAL,
  "Farm_ID" REAL,
  "Rank" REAL
);
