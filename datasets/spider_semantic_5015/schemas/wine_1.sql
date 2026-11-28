CREATE TABLE "grapes" (
  "ID" REAL,
  "Grape" TEXT,
  "Color" TEXT
);

CREATE TABLE "appellations" (
  "No" REAL,
  "Appelation" TEXT,
  "County" TEXT,
  "State" TEXT,
  "Area" TEXT,
  "isAVA" TEXT
);

CREATE TABLE "wine" (
  "No" REAL,
  "Grape" TEXT,
  "Winery" TEXT,
  "Appelation" TEXT,
  "State" TEXT,
  "Name" TEXT,
  "Year" REAL,
  "Price" REAL,
  "Score" REAL,
  "Cases" REAL,
  "Drink" TEXT
);
