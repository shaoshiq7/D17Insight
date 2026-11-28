CREATE TABLE "Movie" (
  "mID" REAL,
  "title" TEXT,
  "year" REAL,
  "director" TEXT
);

CREATE TABLE "Reviewer" (
  "rID" REAL,
  "name" TEXT
);

CREATE TABLE "Rating" (
  "rID" REAL,
  "mID" REAL,
  "stars" REAL,
  "ratingDate" TEXT
);
