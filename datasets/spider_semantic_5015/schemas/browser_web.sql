CREATE TABLE "Web_client_accelerator" (
  "id" REAL,
  "name" TEXT,
  "Operating_system" TEXT,
  "Client" TEXT,
  "Connection" TEXT
);

CREATE TABLE "browser" (
  "id" REAL,
  "name" TEXT,
  "market_share" REAL
);

CREATE TABLE "accelerator_compatible_browser" (
  "accelerator_id" REAL,
  "browser_id" REAL,
  "compatible_since_year" REAL
);
