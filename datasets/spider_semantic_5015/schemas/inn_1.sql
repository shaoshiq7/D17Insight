CREATE TABLE "Rooms" (
  "RoomId" TEXT,
  "roomName" TEXT,
  "beds" REAL,
  "bedType" TEXT,
  "maxOccupancy" REAL,
  "basePrice" REAL,
  "decor" TEXT
);

CREATE TABLE "Reservations" (
  "Code" REAL,
  "Room" TEXT,
  "CheckIn" TEXT,
  "CheckOut" TEXT,
  "Rate" REAL,
  "LastName" TEXT,
  "FirstName" TEXT,
  "Adults" REAL,
  "Kids" REAL
);
