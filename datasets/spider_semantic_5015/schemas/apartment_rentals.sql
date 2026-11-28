CREATE TABLE "Apartment_Buildings" (
  "building_id" REAL,
  "building_short_name" TEXT,
  "building_full_name" TEXT,
  "building_description" TEXT,
  "building_address" TEXT,
  "building_manager" TEXT,
  "building_phone" TEXT
);

CREATE TABLE "Apartments" (
  "apt_id" REAL,
  "building_id" REAL,
  "apt_type_code" TEXT,
  "apt_number" TEXT,
  "bathroom_count" REAL,
  "bedroom_count" REAL,
  "room_count" TEXT
);

CREATE TABLE "Apartment_Facilities" (
  "apt_id" REAL,
  "facility_code" TEXT
);

CREATE TABLE "Guests" (
  "guest_id" REAL,
  "gender_code" TEXT,
  "guest_first_name" TEXT,
  "guest_last_name" TEXT,
  "date_of_birth" TEXT
);

CREATE TABLE "Apartment_Bookings" (
  "apt_booking_id" REAL,
  "apt_id" REAL,
  "guest_id" REAL,
  "booking_status_code" TEXT,
  "booking_start_date" TEXT,
  "booking_end_date" TEXT
);

CREATE TABLE "View_Unit_Status" (
  "apt_id" REAL,
  "apt_booking_id" REAL,
  "status_date" TEXT,
  "available_yn" TEXT
);
