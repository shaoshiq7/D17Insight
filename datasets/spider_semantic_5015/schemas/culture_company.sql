CREATE TABLE "book_club" (
  "book_club_id" REAL,
  "Year" REAL,
  "Author_or_Editor" TEXT,
  "Book_Title" TEXT,
  "Publisher" TEXT,
  "Category" TEXT,
  "Result" TEXT
);

CREATE TABLE "movie" (
  "movie_id" REAL,
  "Title" TEXT,
  "Year" REAL,
  "Director" TEXT,
  "Budget_million" REAL,
  "Gross_worldwide" REAL
);

CREATE TABLE "culture_company" (
  "Company_name" TEXT,
  "Type" TEXT,
  "Incorporated_in" TEXT,
  "Group_Equity_Shareholding" REAL,
  "book_club_id" TEXT,
  "movie_id" TEXT
);
