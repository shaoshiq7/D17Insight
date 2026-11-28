CREATE TABLE "Addresses" (
  "address_id" REAL,
  "line_1_number_building" TEXT,
  "town_city" TEXT,
  "zip_postcode" TEXT,
  "state_province_county" TEXT,
  "country" TEXT
);

CREATE TABLE "Services" (
  "service_id" REAL,
  "service_type_code" TEXT,
  "service_name" TEXT,
  "service_descriptio" TEXT
);

CREATE TABLE "Forms" (
  "form_id" REAL,
  "form_type_code" TEXT,
  "service_id" REAL,
  "form_number" TEXT,
  "form_name" TEXT,
  "form_description" TEXT
);

CREATE TABLE "Individuals" (
  "individual_id" REAL,
  "individual_first_name" TEXT,
  "individual_middle_name" TEXT,
  "inidividual_phone" TEXT,
  "individual_email" TEXT,
  "individual_address" TEXT,
  "individual_last_name" TEXT
);

CREATE TABLE "Organizations" (
  "organization_id" REAL,
  "date_formed" TEXT,
  "organization_name" TEXT,
  "uk_vat_number" TEXT
);

CREATE TABLE "Parties" (
  "party_id" REAL,
  "payment_method_code" TEXT,
  "party_phone" TEXT,
  "party_email" TEXT
);

CREATE TABLE "Organization_Contact_Individuals" (
  "individual_id" REAL,
  "organization_id" REAL,
  "date_contact_from" TEXT,
  "date_contact_to" TEXT
);

CREATE TABLE "Party_Addresses" (
  "party_id" REAL,
  "address_id" REAL,
  "date_address_from" TEXT,
  "address_type_code" TEXT,
  "date_address_to" TEXT
);

CREATE TABLE "Party_Forms" (
  "party_id" REAL,
  "form_id" REAL,
  "date_completion_started" TEXT,
  "form_status_code" TEXT,
  "date_fully_completed" TEXT
);

CREATE TABLE "Party_Services" (
  "booking_id" REAL,
  "customer_id" REAL,
  "service_id" REAL,
  "service_datetime" TEXT,
  "booking_made_date" TEXT
);
