CREATE TABLE "festival_detail" (
  "Festival_ID" REAL,
  "Festival_Name" TEXT,
  "Chair_Name" TEXT,
  "Location" TEXT,
  "Year" REAL,
  "Num_of_Audience" REAL
);

CREATE TABLE "artwork" (
  "Artwork_ID" REAL,
  "Type" TEXT,
  "Name" TEXT
);

CREATE TABLE "nomination" (
  "Artwork_ID" REAL,
  "Festival_ID" REAL,
  "Result" TEXT
);
