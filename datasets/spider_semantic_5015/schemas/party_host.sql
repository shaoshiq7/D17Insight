CREATE TABLE "party" (
  "Party_ID" REAL,
  "Party_Theme" TEXT,
  "Location" TEXT,
  "First_year" TEXT,
  "Last_year" TEXT,
  "Number_of_hosts" REAL
);

CREATE TABLE "host" (
  "Host_ID" REAL,
  "Name" TEXT,
  "Nationality" TEXT,
  "Age" TEXT
);

CREATE TABLE "party_host" (
  "Party_ID" REAL,
  "Host_ID" REAL,
  "Is_Main_in_Charge" TEXT
);
