CREATE TABLE "member" (
  "Member_ID" REAL,
  "Card_Number" TEXT,
  "Name" TEXT,
  "Hometown" TEXT,
  "Level" REAL
);

CREATE TABLE "branch" (
  "Branch_ID" REAL,
  "Name" TEXT,
  "Open_year" TEXT,
  "Address_road" TEXT,
  "City" TEXT,
  "membership_amount" TEXT
);

CREATE TABLE "membership_register_branch" (
  "Member_ID" REAL,
  "Branch_ID" TEXT,
  "Register_Year" TEXT
);

CREATE TABLE "purchase" (
  "Member_ID" REAL,
  "Branch_ID" TEXT,
  "Year" TEXT,
  "Total_pounds" REAL
);
