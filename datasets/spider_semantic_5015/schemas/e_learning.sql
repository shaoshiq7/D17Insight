CREATE TABLE "Course_Authors_and_Tutors" (
  "author_id" REAL,
  "author_tutor_ATB" TEXT,
  "login_name" TEXT,
  "password" TEXT,
  "personal_name" TEXT,
  "middle_name" TEXT,
  "family_name" TEXT,
  "gender_mf" TEXT,
  "address_line_1" TEXT
);

CREATE TABLE "Students" (
  "student_id" REAL,
  "date_of_registration" TEXT,
  "date_of_latest_logon" TEXT,
  "login_name" TEXT,
  "password" TEXT,
  "personal_name" TEXT,
  "middle_name" TEXT,
  "family_name" TEXT
);

CREATE TABLE "Subjects" (
  "subject_id" REAL,
  "subject_name" TEXT
);

CREATE TABLE "Courses" (
  "course_id" REAL,
  "author_id" REAL,
  "subject_id" REAL,
  "course_name" TEXT,
  "course_description" TEXT
);

CREATE TABLE "Student_Course_Enrolment" (
  "registration_id" REAL,
  "student_id" REAL,
  "course_id" REAL,
  "date_of_enrolment" TEXT,
  "date_of_completion" TEXT
);

CREATE TABLE "Student_Tests_Taken" (
  "registration_id" REAL,
  "date_test_taken" TEXT,
  "test_result" TEXT
);
