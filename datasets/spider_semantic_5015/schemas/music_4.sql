CREATE TABLE "artist" (
  "Artist_ID" REAL,
  "Artist" TEXT,
  "Age" REAL,
  "Famous_Title" TEXT,
  "Famous_Release_date" TEXT
);

CREATE TABLE "volume" (
  "Volume_ID" REAL,
  "Volume_Issue" TEXT,
  "Issue_Date" TEXT,
  "Weeks_on_Top" REAL,
  "Song" TEXT,
  "Artist_ID" REAL
);

CREATE TABLE "music_festival" (
  "ID" REAL,
  "Music_Festival" TEXT,
  "Date_of_ceremony" TEXT,
  "Category" TEXT,
  "Volume" REAL,
  "Result" TEXT
);
