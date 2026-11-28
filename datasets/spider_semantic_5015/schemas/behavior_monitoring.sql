CREATE TABLE "Ref_Address_Types" (
  "address_type_code" TEXT,
  "address_type_description" TEXT
);

CREATE TABLE "Ref_Detention_Type" (
  "detention_type_code" TEXT,
  "detention_type_description" TEXT
);

CREATE TABLE "Ref_Incident_Type" (
  "incident_type_code" TEXT,
  "incident_type_description" TEXT
);

CREATE TABLE "Addresses" (
  "address_id" REAL,
  "line_1" TEXT,
  "line_2" TEXT,
  "line_3" TEXT,
  "city" TEXT,
  "zip_postcode" TEXT,
  "state_province_county" TEXT,
  "country" TEXT,
  "other_address_details" TEXT
);

CREATE TABLE "Students" (
  "student_id" REAL,
  "address_id" REAL,
  "first_name" TEXT,
  "middle_name" TEXT,
  "last_name" TEXT,
  "cell_mobile_number" TEXT,
  "email_address" TEXT,
  "date_first_rental" TEXT,
  "date_left_university" TEXT,
  "other_student_details" TEXT
);

CREATE TABLE "Teachers" (
  "teacher_id" REAL,
  "address_id" REAL,
  "first_name" TEXT,
  "middle_name" TEXT,
  "last_name" TEXT,
  "gender" TEXT,
  "cell_mobile_number" TEXT,
  "email_address" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Assessment_Notes" (
  "notes_id" REAL,
  "student_id" REAL,
  "teacher_id" REAL,
  "date_of_notes" TEXT,
  "text_of_notes" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Behavior_Incident" (
  "incident_id" REAL,
  "incident_type_code" TEXT,
  "student_id" REAL,
  "date_incident_start" TEXT,
  "date_incident_end" TEXT,
  "incident_summary" TEXT,
  "recommendations" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Detention" (
  "detention_id" REAL,
  "detention_type_code" TEXT,
  "teacher_id" REAL,
  "datetime_detention_start" TEXT,
  "datetime_detention_end" TEXT,
  "detention_summary" TEXT,
  "other_details" TEXT
);

CREATE TABLE "Student_Addresses" (
  "student_id" REAL,
  "address_id" REAL,
  "date_address_from" TEXT,
  "date_address_to" TEXT,
  "monthly_rental" REAL,
  "other_details" TEXT
);

CREATE TABLE "Students_in_Detention" (
  "student_id" REAL,
  "detention_id" REAL,
  "incident_id" REAL
);
