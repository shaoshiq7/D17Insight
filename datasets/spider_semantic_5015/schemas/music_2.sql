CREATE TABLE "Songs" (
  "SongId" REAL,
  "Title" TEXT
);

CREATE TABLE "Albums" (
  "AId" REAL,
  "Title" TEXT,
  "Year" REAL,
  "Label" TEXT,
  "Type" TEXT
);

CREATE TABLE "Band" (
  "Id" REAL,
  "Firstname" TEXT,
  "Lastname" TEXT
);

CREATE TABLE "Instruments" (
  "SongId" REAL,
  "BandmateId" REAL,
  "Instrument" TEXT
);

CREATE TABLE "Performance" (
  "SongId" REAL,
  "Bandmate" REAL,
  "StagePosition" TEXT
);

CREATE TABLE "Tracklists" (
  "AlbumId" REAL,
  "Position" REAL,
  "SongId" REAL
);

CREATE TABLE "Vocals" (
  "SongId" REAL,
  "Bandmate" REAL,
  "Type" TEXT
);
