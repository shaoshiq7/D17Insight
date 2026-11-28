CREATE TABLE "circuits" (
  "circuitId" REAL,
  "circuitRef" TEXT,
  "name" TEXT,
  "location" TEXT,
  "country" TEXT,
  "lat" REAL,
  "lng" REAL,
  "alt" REAL,
  "url" TEXT
);

CREATE TABLE "races" (
  "raceId" REAL,
  "year" REAL,
  "round" REAL,
  "circuitId" REAL,
  "name" TEXT,
  "date" TEXT,
  "time" TEXT,
  "url" TEXT
);

CREATE TABLE "drivers" (
  "driverId" REAL,
  "driverRef" TEXT,
  "number" REAL,
  "code" TEXT,
  "forename" TEXT,
  "surname" TEXT,
  "dob" TEXT,
  "nationality" TEXT,
  "url" TEXT
);

CREATE TABLE "status" (
  "statusId" REAL,
  "status" TEXT
);

CREATE TABLE "seasons" (
  "year" REAL,
  "url" TEXT
);

CREATE TABLE "constructors" (
  "constructorId" REAL,
  "constructorRef" TEXT,
  "name" TEXT,
  "nationality" TEXT,
  "url" TEXT
);

CREATE TABLE "constructorStandings" (
  "constructorStandingsId" REAL,
  "raceId" REAL,
  "constructorId" REAL,
  "points" REAL,
  "position" REAL,
  "positionText" TEXT,
  "wins" REAL
);

CREATE TABLE "results" (
  "resultId" REAL,
  "raceId" REAL,
  "driverId" REAL,
  "constructorId" REAL,
  "number" REAL,
  "grid" REAL,
  "position" REAL,
  "positionText" TEXT,
  "positionOrder" REAL,
  "points" REAL,
  "laps" REAL,
  "time" TEXT,
  "milliseconds" REAL,
  "fastestLap" REAL,
  "rank" REAL,
  "fastestLapTime" TEXT,
  "fastestLapSpeed" TEXT,
  "statusId" REAL
);

CREATE TABLE "driverStandings" (
  "driverStandingsId" REAL,
  "raceId" REAL,
  "driverId" REAL,
  "points" REAL,
  "position" REAL,
  "positionText" TEXT,
  "wins" REAL
);

CREATE TABLE "constructorResults" (
  "constructorResultsId" REAL,
  "raceId" REAL,
  "constructorId" REAL,
  "points" REAL,
  "status" REAL
);

CREATE TABLE "qualifying" (
  "qualifyId" REAL,
  "raceId" REAL,
  "driverId" REAL,
  "constructorId" REAL,
  "number" REAL,
  "position" REAL,
  "q1" TEXT,
  "q2" TEXT,
  "q3" TEXT
);

CREATE TABLE "pitStops" (
  "raceId" REAL,
  "driverId" REAL,
  "stop" REAL,
  "lap" REAL,
  "time" TEXT,
  "duration" TEXT,
  "milliseconds" REAL
);

CREATE TABLE "lapTimes" (
  "raceId" REAL,
  "driverId" REAL,
  "lap" REAL,
  "position" REAL,
  "time" TEXT,
  "milliseconds" REAL
);
