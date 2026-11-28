CREATE TABLE "item" (
  "i_id" REAL,
  "title" TEXT
);

CREATE TABLE "review" (
  "a_id" REAL,
  "u_id" REAL,
  "i_id" REAL,
  "rating" REAL,
  "rank" REAL
);

CREATE TABLE "useracct" (
  "u_id" REAL,
  "name" TEXT
);

CREATE TABLE "trust" (
  "source_u_id" REAL,
  "target_u_id" REAL,
  "trust" REAL
);
