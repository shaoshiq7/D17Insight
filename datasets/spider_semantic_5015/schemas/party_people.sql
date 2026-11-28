CREATE TABLE "region" (
  "Region_ID" REAL,
  "Region_name" TEXT,
  "Date" TEXT,
  "Label" TEXT,
  "Format" TEXT,
  "Catalogue" TEXT
);

CREATE TABLE "party" (
  "Party_ID" REAL,
  "Minister" TEXT,
  "Took_office" TEXT,
  "Left_office" TEXT,
  "Region_ID" REAL,
  "Party_name" TEXT
);

CREATE TABLE "member" (
  "Member_ID" REAL,
  "Member_Name" TEXT,
  "Party_ID" TEXT,
  "In_office" TEXT
);

CREATE TABLE "party_events" (
  "Event_ID" REAL,
  "Event_Name" TEXT,
  "Party_ID" REAL,
  "Member_in_charge_ID" REAL
);
