CREATE TABLE "Album" (
  "AlbumId" REAL,
  "Title" TEXT,
  "ArtistId" REAL
);

CREATE TABLE "Artist" (
  "ArtistId" REAL,
  "Name" TEXT
);

CREATE TABLE "Customer" (
  "CustomerId" REAL,
  "FirstName" TEXT,
  "LastName" TEXT,
  "Company" TEXT,
  "Address" TEXT,
  "City" TEXT,
  "State" TEXT,
  "Country" TEXT,
  "PostalCode" TEXT,
  "Phone" TEXT,
  "Fax" TEXT,
  "Email" TEXT,
  "SupportRepId" REAL
);

CREATE TABLE "Employee" (
  "EmployeeId" REAL,
  "LastName" TEXT,
  "FirstName" TEXT,
  "Title" TEXT,
  "ReportsTo" REAL,
  "BirthDate" TEXT,
  "HireDate" TEXT,
  "Address" TEXT,
  "City" TEXT,
  "State" TEXT,
  "Country" TEXT,
  "PostalCode" TEXT,
  "Phone" TEXT,
  "Fax" TEXT,
  "Email" TEXT
);

CREATE TABLE "Genre" (
  "GenreId" REAL,
  "Name" TEXT
);

CREATE TABLE "Invoice" (
  "InvoiceId" REAL,
  "CustomerId" REAL,
  "InvoiceDate" TEXT,
  "BillingAddress" TEXT,
  "BillingCity" TEXT,
  "BillingState" TEXT,
  "BillingCountry" TEXT,
  "BillingPostalCode" TEXT,
  "Total" REAL
);

CREATE TABLE "InvoiceLine" (
  "InvoiceLineId" REAL,
  "InvoiceId" REAL,
  "TrackId" REAL,
  "UnitPrice" REAL,
  "Quantity" REAL
);

CREATE TABLE "MediaType" (
  "MediaTypeId" REAL,
  "Name" TEXT
);

CREATE TABLE "Playlist" (
  "PlaylistId" REAL,
  "Name" TEXT
);

CREATE TABLE "PlaylistTrack" (
  "PlaylistId" REAL,
  "TrackId" REAL
);

CREATE TABLE "Track" (
  "TrackId" REAL,
  "Name" TEXT,
  "AlbumId" REAL,
  "MediaTypeId" REAL,
  "GenreId" REAL,
  "Composer" TEXT,
  "Milliseconds" REAL,
  "Bytes" REAL,
  "UnitPrice" REAL
);
