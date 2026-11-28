CREATE TABLE "classroom" (
  "building" TEXT,
  "room_number" TEXT,
  "capacity" REAL
);

CREATE TABLE "department" (
  "dept_name" TEXT,
  "building" TEXT,
  "budget" REAL
);

CREATE TABLE "course" (
  "course_id" TEXT,
  "title" TEXT,
  "dept_name" TEXT,
  "credits" REAL
);

CREATE TABLE "instructor" (
  "ID" TEXT,
  "name" TEXT,
  "dept_name" TEXT,
  "salary" REAL
);

CREATE TABLE "section" (
  "course_id" TEXT,
  "sec_id" TEXT,
  "semester" TEXT,
  "year" REAL,
  "building" TEXT,
  "room_number" TEXT,
  "time_slot_id" TEXT
);

CREATE TABLE "teaches" (
  "ID" TEXT,
  "course_id" TEXT,
  "sec_id" TEXT,
  "semester" TEXT,
  "year" REAL
);

CREATE TABLE "student" (
  "ID" TEXT,
  "name" TEXT,
  "dept_name" TEXT,
  "tot_cred" REAL
);

CREATE TABLE "takes" (
  "ID" TEXT,
  "course_id" TEXT,
  "sec_id" TEXT,
  "semester" TEXT,
  "year" REAL,
  "grade" TEXT
);

CREATE TABLE "advisor" (
  "s_ID" TEXT,
  "i_ID" TEXT
);

CREATE TABLE "time_slot" (
  "time_slot_id" TEXT,
  "day" TEXT,
  "start_hr" REAL,
  "start_min" REAL,
  "end_hr" REAL,
  "end_min" REAL
);

CREATE TABLE "prereq" (
  "course_id" TEXT,
  "prereq_id" TEXT
);
