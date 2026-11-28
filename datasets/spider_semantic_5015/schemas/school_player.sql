CREATE TABLE "school" (
  "School_ID" REAL,
  "School" TEXT,
  "Location" TEXT,
  "Enrollment" REAL,
  "Founded" REAL,
  "Denomination" TEXT,
  "Boys_or_Girls" TEXT,
  "Day_or_Boarding" TEXT,
  "Year_Entered_Competition" REAL,
  "School_Colors" TEXT
);

CREATE TABLE "school_details" (
  "School_ID" REAL,
  "Nickname" TEXT,
  "Colors" TEXT,
  "League" TEXT,
  "Class" TEXT,
  "Division" TEXT
);

CREATE TABLE "school_performance" (
  "School_Id" REAL,
  "School_Year" TEXT,
  "Class_A" TEXT,
  "Class_AA" TEXT
);

CREATE TABLE "player" (
  "Player_ID" REAL,
  "Player" TEXT,
  "Team" TEXT,
  "Age" REAL,
  "Position" TEXT,
  "School_ID" REAL
);
