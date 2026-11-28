CREATE TABLE "genre" (
  "g_name" TEXT,
  "rating" TEXT,
  "most_popular_in" TEXT
);

CREATE TABLE "artist" (
  "artist_name" TEXT,
  "country" TEXT,
  "gender" TEXT,
  "preferred_genre" TEXT
);

CREATE TABLE "files" (
  "f_id" REAL,
  "artist_name" TEXT,
  "file_size" TEXT,
  "duration" TEXT,
  "formats" TEXT
);

CREATE TABLE "song" (
  "song_name" TEXT,
  "artist_name" TEXT,
  "country" TEXT,
  "f_id" REAL,
  "genre_is" TEXT,
  "rating" REAL,
  "languages" TEXT,
  "releasedate" TEXT,
  "resolution" REAL
);
