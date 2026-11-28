CREATE TABLE "film" (
  "Film_ID" REAL,
  "Title" TEXT,
  "Studio" TEXT,
  "Director" TEXT,
  "Gross_in_dollar" REAL
);

CREATE TABLE "market" (
  "Market_ID" REAL,
  "Country" TEXT,
  "Number_cities" REAL
);

CREATE TABLE "film_market_estimation" (
  "Estimation_ID" REAL,
  "Low_Estimate" REAL,
  "High_Estimate" REAL,
  "Film_ID" REAL,
  "Type" TEXT,
  "Market_ID" REAL,
  "Year" REAL
);
