CREATE TABLE "swimmer" (
  "ID" REAL,
  "name" TEXT,
  "Nationality" TEXT,
  "meter_100" REAL,
  "meter_200" TEXT,
  "meter_300" TEXT,
  "meter_400" TEXT,
  "meter_500" TEXT,
  "meter_600" TEXT,
  "meter_700" TEXT,
  "Time" TEXT
);

CREATE TABLE "stadium" (
  "ID" REAL,
  "name" TEXT,
  "Capacity" REAL,
  "City" TEXT,
  "Country" TEXT,
  "Opening_year" REAL
);

CREATE TABLE "event" (
  "ID" REAL,
  "Name" TEXT,
  "Stadium_ID" REAL,
  "Year" TEXT
);

CREATE TABLE "record" (
  "ID" REAL,
  "Result" TEXT,
  "Swimmer_ID" REAL,
  "Event_ID" REAL
);
