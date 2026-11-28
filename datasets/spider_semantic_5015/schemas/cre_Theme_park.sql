CREATE TABLE "Ref_Hotel_Star_Ratings" (
  "star_rating_code" TEXT,
  "star_rating_description" TEXT
);

CREATE TABLE "Locations" (
  "Location_ID" REAL,
  "Location_Name" TEXT,
  "Address" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Ref_Attraction_Types" (
  "Attraction_Type_Code" TEXT,
  "Attraction_Type_Description" TEXT
);

CREATE TABLE "Visitors" (
  "Tourist_ID" REAL,
  "Tourist_Details" TEXT
);

CREATE TABLE "Features" (
  "Feature_ID" REAL,
  "Feature_Details" TEXT
);

CREATE TABLE "Hotels" (
  "hotel_id" REAL,
  "star_rating_code" TEXT,
  "pets_allowed_yn" TEXT,
  "price_range" REAL,
  "other_hotel_details" TEXT
);

CREATE TABLE "Tourist_Attractions" (
  "Tourist_Attraction_ID" REAL,
  "Attraction_Type_Code" TEXT,
  "Location_ID" REAL,
  "How_to_Get_There" TEXT,
  "Name" TEXT,
  "Description" TEXT,
  "Opening_Hours" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Street_Markets" (
  "Market_ID" REAL,
  "Market_Details" TEXT
);

CREATE TABLE "Shops" (
  "Shop_ID" REAL,
  "Shop_Details" TEXT
);

CREATE TABLE "Museums" (
  "Museum_ID" REAL,
  "Museum_Details" TEXT
);

CREATE TABLE "Royal_Family" (
  "Royal_Family_ID" REAL,
  "Royal_Family_Details" TEXT
);

CREATE TABLE "Theme_Parks" (
  "Theme_Park_ID" REAL,
  "Theme_Park_Details" TEXT
);

CREATE TABLE "Visits" (
  "Visit_ID" REAL,
  "Tourist_Attraction_ID" REAL,
  "Tourist_ID" REAL,
  "Visit_Date" TEXT,
  "Visit_Details" TEXT
);

CREATE TABLE "Photos" (
  "Photo_ID" REAL,
  "Tourist_Attraction_ID" REAL,
  "Name" TEXT,
  "Description" TEXT,
  "Filename" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Staff" (
  "Staff_ID" REAL,
  "Tourist_Attraction_ID" REAL,
  "Name" TEXT,
  "Other_Details" TEXT
);

CREATE TABLE "Tourist_Attraction_Features" (
  "Tourist_Attraction_ID" REAL,
  "Feature_ID" REAL
);
