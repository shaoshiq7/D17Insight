CREATE TABLE "follows" (
  "f1" REAL,
  "f2" REAL
);

CREATE TABLE "tweets" (
  "id" REAL,
  "uid" REAL,
  "text" TEXT,
  "createdate" TEXT
);

CREATE TABLE "user_profiles" (
  "uid" REAL,
  "name" TEXT,
  "email" TEXT,
  "partitionid" REAL,
  "followers" REAL
);
