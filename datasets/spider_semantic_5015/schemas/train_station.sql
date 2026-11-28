CREATE TABLE "station" (
  "Station_ID" REAL,
  "Name" TEXT,
  "Annual_entry_exit" REAL,
  "Annual_interchanges" REAL,
  "Total_Passengers" REAL,
  "Location" TEXT,
  "Main_Services" TEXT,
  "Number_of_Platforms" REAL
);

CREATE TABLE "train" (
  "Train_ID" REAL,
  "Name" TEXT,
  "Time" TEXT,
  "Service" TEXT
);

CREATE TABLE "train_station" (
  "Train_ID" REAL,
  "Station_ID" REAL
);
