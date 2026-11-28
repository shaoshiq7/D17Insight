CREATE TABLE "School" (
  "School_id" TEXT,
  "School_name" TEXT,
  "Location" TEXT,
  "Mascot" TEXT,
  "Enrollment" REAL,
  "IHSAA_Class" TEXT,
  "IHSAA_Football_Class" TEXT,
  "County" TEXT
);

CREATE TABLE "budget" (
  "School_id" REAL,
  "Year" REAL,
  "Budgeted" REAL,
  "total_budget_percent_budgeted" REAL,
  "Invested" REAL,
  "total_budget_percent_invested" REAL,
  "Budget_invested_percent" TEXT
);

CREATE TABLE "endowment" (
  "endowment_id" REAL,
  "School_id" REAL,
  "donator_name" TEXT,
  "amount" REAL
);
