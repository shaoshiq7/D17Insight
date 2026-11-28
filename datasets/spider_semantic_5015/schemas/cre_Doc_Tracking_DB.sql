CREATE TABLE "Ref_Document_Types" (
  "Document_Type_Code" TEXT,
  "Document_Type_Name" TEXT,
  "Document_Type_Description" TEXT
);

CREATE TABLE "Ref_Calendar" (
  "Calendar_Date" TEXT,
  "Day_Number" REAL
);

CREATE TABLE "Ref_Locations" (
  "Location_Code" TEXT,
  "Location_Name" TEXT,
  "Location_Description" TEXT
);

CREATE TABLE "Roles" (
  "Role_Code" TEXT,
  "Role_Name" TEXT,
  "Role_Description" TEXT
);

CREATE TABLE "All_Documents" (
  "Document_ID" REAL,
  "Date_Stored" TEXT,
  "Document_Type_Code" TEXT,
  "Document_Name" TEXT,
  "Document_Description" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Employees" (
  "Employee_ID" REAL,
  "Role_Code" TEXT,
  "Employee_Name" TEXT,
  "Gender_MFU" TEXT,
  "Date_of_Birth" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Document_Locations" (
  "Document_ID" REAL,
  "Location_Code" TEXT,
  "Date_in_Location_From" TEXT,
  "Date_in_Locaton_To" TEXT
);

CREATE TABLE "Documents_to_be_Destroyed" (
  "Document_ID" REAL,
  "Destruction_Authorised_by_Employee_ID" REAL,
  "Destroyed_by_Employee_ID" REAL,
  "Planned_Destruction_Date" TEXT,
  "Actual_Destruction_Date" TEXT,
  "Other_Details" TEXT
);
