CREATE TABLE "county_public_safety" (
  "County_ID" REAL,
  "Name" TEXT,
  "Population" REAL,
  "Police_officers" REAL,
  "Residents_per_officer" REAL,
  "Case_burden" REAL,
  "Crime_rate" REAL,
  "Police_force" TEXT,
  "Location" TEXT
);

CREATE TABLE "city" (
  "City_ID" REAL,
  "County_ID" REAL,
  "Name" TEXT,
  "White" REAL,
  "Black" REAL,
  "Amerindian" REAL,
  "Asian" REAL,
  "Multiracial" REAL,
  "Hispanic" REAL
);
