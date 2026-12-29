CREATE TABLE inventory (
    listing_id INTEGER PRIMARY KEY REFERENCES listings(id),
    quantity INTEGER NOT NULL CHECK(quantity>=0),
    measure TEXT NOT NULL CHECK(measure IN ('count','g'))
) STRICT;
CREATE TABLE service_resources (
    id INTEGER PRIMARY KEY,
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    name TEXT NOT NULL,
    UNIQUE(provider_id,name)
) STRICT;
CREATE TABLE availability_rules (
    id INTEGER PRIMARY KEY,
    listing_id INTEGER NOT NULL REFERENCES listings(id),
    resource_id INTEGER NOT NULL REFERENCES service_resources(id),
    first_day TEXT NOT NULL,
    last_day TEXT NOT NULL CHECK(last_day>=first_day),
    weekday INTEGER CHECK(weekday BETWEEN 0 AND 6),
    start_min INTEGER NOT NULL CHECK(start_min BETWEEN 0 AND 1439),
    end_min INTEGER NOT NULL CHECK(end_min>start_min AND end_min<=2880),
    capacity INTEGER NOT NULL CHECK(capacity>0),
    editor INTEGER NOT NULL REFERENCES users(id)
) STRICT;
CREATE INDEX resource_calendar ON availability_rules(resource_id,first_day,last_day);
CREATE TABLE availability_exceptions (
    listing_id INTEGER NOT NULL REFERENCES listings(id),
    day TEXT NOT NULL,
    PRIMARY KEY(listing_id,day)
) STRICT;
CREATE TABLE pickup_points (
    listing_id INTEGER PRIMARY KEY REFERENCES listings(id),
    point TEXT NOT NULL,
    instructions TEXT NOT NULL
) STRICT;
