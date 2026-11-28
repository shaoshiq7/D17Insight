CREATE TABLE "Addresses" (
  "address_id" REAL,
  "line_1" TEXT,
  "line_2" TEXT,
  "city" TEXT,
  "zip_postcode" TEXT,
  "state_province_county" TEXT,
  "country" TEXT
);

CREATE TABLE "People" (
  "person_id" REAL,
  "first_name" TEXT,
  "middle_name" TEXT,
  "last_name" TEXT,
  "cell_mobile_number" TEXT,
  "email_address" TEXT,
  "login_name" TEXT,
  "password" TEXT
);

CREATE TABLE "Students" (
  "student_id" REAL,
  "student_details" TEXT
);

CREATE TABLE "Courses" (
  "course_id" TEXT,
  "course_name" TEXT,
  "course_description" TEXT,
  "other_details" TEXT
);

CREATE TABLE "People_Addresses" (
  "person_address_id" REAL,
  "person_id" REAL,
  "address_id" REAL,
  "date_from" TEXT,
  "date_to" TEXT
);

CREATE TABLE "Student_Course_Registrations" (
  "student_id" REAL,
  "course_id" REAL,
  "registration_date" TEXT
);

CREATE TABLE "Student_Course_Attendance" (
  "student_id" REAL,
  "course_id" REAL,
  "date_of_attendance" TEXT
);

CREATE TABLE "Candidates" (
  "candidate_id" REAL,
  "candidate_details" TEXT
);

CREATE TABLE "Candidate_Assessments" (
  "candidate_id" REAL,
  "qualification" TEXT,
  "assessment_date" TEXT,
  "asessment_outcome_code" TEXT
);
