CREATE TABLE "Roles" (
  "role_code" TEXT,
  "role_description" TEXT
);

CREATE TABLE "Users" (
  "user_id" REAL,
  "role_code" TEXT,
  "user_name" TEXT,
  "user_login" TEXT,
  "password" TEXT
);

CREATE TABLE "Document_Structures" (
  "document_structure_code" TEXT,
  "parent_document_structure_code" TEXT,
  "document_structure_description" TEXT
);

CREATE TABLE "Functional_Areas" (
  "functional_area_code" TEXT,
  "parent_functional_area_code" TEXT,
  "functional_area_description" TEXT
);

CREATE TABLE "Images" (
  "image_id" REAL,
  "image_alt_text" TEXT,
  "image_name" TEXT,
  "image_url" TEXT
);

CREATE TABLE "Documents" (
  "document_code" TEXT,
  "document_structure_code" TEXT,
  "document_type_code" TEXT,
  "access_count" REAL,
  "document_name" TEXT
);

CREATE TABLE "Document_Functional_Areas" (
  "document_code" TEXT,
  "functional_area_code" TEXT
);

CREATE TABLE "Document_Sections" (
  "section_id" REAL,
  "document_code" TEXT,
  "section_sequence" REAL,
  "section_code" TEXT,
  "section_title" TEXT
);

CREATE TABLE "Document_Sections_Images" (
  "section_id" REAL,
  "image_id" REAL
);
