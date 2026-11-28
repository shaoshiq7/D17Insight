CREATE TABLE "routes" (
  "rid" REAL,
  "dst_apid" REAL,
  "dst_ap" TEXT,
  "src_apid" REAL,
  "src_ap" TEXT,
  "alid" REAL,
  "airline" TEXT,
  "codeshare" TEXT
);

CREATE TABLE "airports" (
  "apid" REAL,
  "name" TEXT,
  "city" TEXT,
  "country" TEXT,
  "x" REAL,
  "y" REAL,
  "elevation" REAL,
  "iata" TEXT,
  "icao" TEXT
);

CREATE TABLE "airlines" (
  "alid" REAL,
  "name" TEXT,
  "iata" TEXT,
  "icao" TEXT,
  "callsign" TEXT,
  "country" TEXT,
  "active" TEXT
);
