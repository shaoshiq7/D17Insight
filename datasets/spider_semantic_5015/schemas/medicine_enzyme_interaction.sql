CREATE TABLE "medicine" (
  "id" REAL,
  "name" TEXT,
  "Trade_Name" TEXT,
  "FDA_approved" TEXT
);

CREATE TABLE "enzyme" (
  "id" REAL,
  "name" TEXT,
  "Location" TEXT,
  "Product" TEXT,
  "Chromosome" TEXT,
  "OMIM" REAL,
  "Porphyria" TEXT
);

CREATE TABLE "medicine_enzyme_interaction" (
  "enzyme_id" REAL,
  "medicine_id" REAL,
  "interaction_type" TEXT
);
