CREATE TABLE "station" (
  "id" REAL,
  "name" TEXT,
  "lat" REAL,
  "long" REAL,
  "dock_count" REAL,
  "city" TEXT,
  "installation_date" TEXT
);

CREATE TABLE "status" (
  "station_id" REAL,
  "bikes_available" REAL,
  "docks_available" REAL,
  "time" TEXT
);

CREATE TABLE "trip" (
  "id" REAL,
  "duration" REAL,
  "start_date" TEXT,
  "start_station_name" TEXT,
  "start_station_id" REAL,
  "end_date" TEXT,
  "end_station_name" TEXT,
  "end_station_id" REAL,
  "bike_id" REAL,
  "subscription_type" TEXT,
  "zip_code" REAL
);

CREATE TABLE "weather" (
  "date" TEXT,
  "max_temperature_f" REAL,
  "mean_temperature_f" REAL,
  "min_temperature_f" REAL,
  "max_dew_point_f" REAL,
  "mean_dew_point_f" REAL,
  "min_dew_point_f" REAL,
  "max_humidity" REAL,
  "mean_humidity" REAL,
  "min_humidity" REAL,
  "max_sea_level_pressure_inches" REAL,
  "mean_sea_level_pressure_inches" REAL,
  "min_sea_level_pressure_inches" REAL,
  "max_visibility_miles" REAL,
  "mean_visibility_miles" REAL,
  "min_visibility_miles" REAL,
  "max_wind_Speed_mph" REAL,
  "mean_wind_speed_mph" REAL,
  "max_gust_speed_mph" REAL,
  "precipitation_inches" REAL,
  "cloud_cover" REAL,
  "events" TEXT,
  "wind_dir_degrees" REAL,
  "zip_code" REAL
);
