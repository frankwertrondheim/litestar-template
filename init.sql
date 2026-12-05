-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create places table
CREATE TABLE IF NOT EXISTS places (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    location GEOMETRY(Point, 4326) NOT NULL
);

-- Create spatial index
CREATE INDEX IF NOT EXISTS idx_places_location ON places USING GIST (location);

-- Insert sample data (Norwegian cities)
INSERT INTO places (name, description, location) VALUES
    ('Oslo', 'Capital of Norway', ST_SetSRID(ST_MakePoint(10.7522, 59.9139), 4326)),
    ('Bergen', 'Second-largest city, cultural hub', ST_SetSRID(ST_MakePoint(5.3221, 60.3913), 4326)),
    ('Trondheim', 'Historic city in central Norway', ST_SetSRID(ST_MakePoint(10.3951, 63.4305), 4326)),
    ('Stavanger', 'Oil capital, gateway to fjords', ST_SetSRID(ST_MakePoint(5.7311, 58.9700), 4326)),
    ('Tromsø', 'Arctic city above the Arctic Circle', ST_SetSRID(ST_MakePoint(18.9553, 69.6492), 4326))
ON CONFLICT DO NOTHING;