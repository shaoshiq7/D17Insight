CREATE TABLE "Physician" (
  "EmployeeID" REAL,
  "Name" TEXT,
  "Position" TEXT,
  "SSN" REAL
);

CREATE TABLE "Department" (
  "DepartmentID" REAL,
  "Name" TEXT,
  "Head" REAL
);

CREATE TABLE "Affiliated_With" (
  "Physician" REAL,
  "Department" REAL,
  "PrimaryAffiliation" TEXT
);

CREATE TABLE "Procedures" (
  "Code" REAL,
  "Name" TEXT,
  "Cost" REAL
);

CREATE TABLE "Trained_In" (
  "Physician" REAL,
  "Treatment" REAL,
  "CertificationDate" TEXT,
  "CertificationExpires" TEXT
);

CREATE TABLE "Patient" (
  "SSN" REAL,
  "Name" TEXT,
  "Address" TEXT,
  "Phone" TEXT,
  "InsuranceID" REAL,
  "PCP" REAL
);

CREATE TABLE "Nurse" (
  "EmployeeID" REAL,
  "Name" TEXT,
  "Position" TEXT,
  "Registered" TEXT,
  "SSN" REAL
);

CREATE TABLE "Appointment" (
  "AppointmentID" REAL,
  "Patient" REAL,
  "PrepNurse" REAL,
  "Physician" REAL,
  "Start" TEXT,
  "End" TEXT,
  "ExaminationRoom" TEXT
);

CREATE TABLE "Medication" (
  "Code" REAL,
  "Name" TEXT,
  "Brand" TEXT,
  "Description" TEXT
);

CREATE TABLE "Prescribes" (
  "Physician" REAL,
  "Patient" REAL,
  "Medication" REAL,
  "Date" TEXT,
  "Appointment" REAL,
  "Dose" TEXT
);

CREATE TABLE "Block" (
  "BlockFloor" REAL,
  "BlockCode" REAL
);

CREATE TABLE "Room" (
  "RoomNumber" REAL,
  "RoomType" TEXT,
  "BlockFloor" REAL,
  "BlockCode" REAL,
  "Unavailable" TEXT
);

CREATE TABLE "On_Call" (
  "Nurse" REAL,
  "BlockFloor" REAL,
  "BlockCode" REAL,
  "OnCallStart" TEXT,
  "OnCallEnd" TEXT
);

CREATE TABLE "Stay" (
  "StayID" REAL,
  "Patient" REAL,
  "Room" REAL,
  "StayStart" TEXT,
  "StayEnd" TEXT
);

CREATE TABLE "Undergoes" (
  "Patient" REAL,
  "Procedures" REAL,
  "Stay" REAL,
  "DateUndergoes" TEXT,
  "Physician" REAL,
  "AssistingNurse" REAL
);
