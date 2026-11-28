CREATE TABLE "county" (
  "County_Id" REAL,
  "County_name" TEXT,
  "Population" REAL,
  "Zip_code" TEXT
);

CREATE TABLE "party" (
  "Party_ID" REAL,
  "Year" REAL,
  "Party" TEXT,
  "Governor" TEXT,
  "Lieutenant_Governor" TEXT,
  "Comptroller" TEXT,
  "Attorney_General" TEXT,
  "US_Senate" TEXT
);

CREATE TABLE "election" (
  "Election_ID" REAL,
  "Counties_Represented" TEXT,
  "District" REAL,
  "Delegate" TEXT,
  "Party" REAL,
  "First_Elected" REAL,
  "Committee" TEXT
);
