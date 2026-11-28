CREATE TABLE "artist" (
  "Artist_ID" REAL,
  "Name" TEXT,
  "Country" TEXT,
  "Year_Join" REAL,
  "Age" REAL
);

CREATE TABLE "exhibition" (
  "Exhibition_ID" REAL,
  "Year" REAL,
  "Theme" TEXT,
  "Artist_ID" REAL,
  "Ticket_Price" REAL
);

CREATE TABLE "exhibition_record" (
  "Exhibition_ID" REAL,
  "Date" TEXT,
  "Attendance" REAL
);
