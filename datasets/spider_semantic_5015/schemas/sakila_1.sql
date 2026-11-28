CREATE TABLE "actor" (
  "actor_id" REAL,
  "first_name" TEXT,
  "last_name" TEXT,
  "last_update" TEXT
);

CREATE TABLE "address" (
  "address_id" REAL,
  "address" TEXT,
  "address2" TEXT,
  "district" TEXT,
  "city_id" REAL,
  "postal_code" TEXT,
  "phone" TEXT,
  "last_update" TEXT
);

CREATE TABLE "category" (
  "category_id" REAL,
  "name" TEXT,
  "last_update" TEXT
);

CREATE TABLE "city" (
  "city_id" REAL,
  "city" TEXT,
  "country_id" REAL,
  "last_update" TEXT
);

CREATE TABLE "country" (
  "country_id" REAL,
  "country" TEXT,
  "last_update" TEXT
);

CREATE TABLE "customer" (
  "customer_id" REAL,
  "store_id" REAL,
  "first_name" TEXT,
  "last_name" TEXT,
  "email" TEXT,
  "address_id" REAL,
  "active" TEXT,
  "create_date" TEXT,
  "last_update" TEXT
);

CREATE TABLE "film" (
  "film_id" REAL,
  "title" TEXT,
  "description" TEXT,
  "release_year" TEXT,
  "language_id" REAL,
  "original_language_id" REAL,
  "rental_duration" REAL,
  "rental_rate" REAL,
  "length" REAL,
  "replacement_cost" REAL,
  "rating" TEXT,
  "special_features" TEXT,
  "last_update" TEXT
);

CREATE TABLE "film_actor" (
  "actor_id" REAL,
  "film_id" REAL,
  "last_update" TEXT
);

CREATE TABLE "film_category" (
  "film_id" REAL,
  "category_id" REAL,
  "last_update" TEXT
);

CREATE TABLE "film_text" (
  "film_id" REAL,
  "title" TEXT,
  "description" TEXT
);

CREATE TABLE "inventory" (
  "inventory_id" REAL,
  "film_id" REAL,
  "store_id" REAL,
  "last_update" TEXT
);

CREATE TABLE "language" (
  "language_id" REAL,
  "name" TEXT,
  "last_update" TEXT
);

CREATE TABLE "payment" (
  "payment_id" REAL,
  "customer_id" REAL,
  "staff_id" REAL,
  "rental_id" REAL,
  "amount" REAL,
  "payment_date" TEXT,
  "last_update" TEXT
);

CREATE TABLE "rental" (
  "rental_id" REAL,
  "rental_date" TEXT,
  "inventory_id" REAL,
  "customer_id" REAL,
  "return_date" TEXT,
  "staff_id" REAL,
  "last_update" TEXT
);

CREATE TABLE "staff" (
  "staff_id" REAL,
  "first_name" TEXT,
  "last_name" TEXT,
  "address_id" REAL,
  "picture" TEXT,
  "email" TEXT,
  "store_id" REAL,
  "active" TEXT,
  "username" TEXT,
  "password" TEXT,
  "last_update" TEXT
);

CREATE TABLE "store" (
  "store_id" REAL,
  "manager_staff_id" REAL,
  "address_id" REAL,
  "last_update" TEXT
);
