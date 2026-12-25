-- Run as owner in a NEW, empty Neon project for Campus Desk.
-- Use the same branch and database for this script and the app.
-- This script creates the table without importing your laptop records.
BEGIN;

CREATE TABLE IF NOT EXISTS public.campus_reports (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind TEXT NOT NULL CHECK (kind IN ('Lost', 'Found')),
    item TEXT NOT NULL CHECK (char_length(trim(item)) BETWEEN 1 AND 60),
    place TEXT NOT NULL CHECK (char_length(trim(place)) BETWEEN 1 AND 60),
    resolved INTEGER NOT NULL DEFAULT 0 CHECK (resolved IN (0, 1)),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Generate a random, undisplayed initial password. After the first run,
-- use Neon > Roles > campus_app > Reset password once, then Connect.
DO $setup$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'campus_app') THEN
        EXECUTE format('CREATE ROLE campus_app LOGIN PASSWORD %L',
                       'Init7!' || replace(gen_random_uuid()::text, '-', ''));
    END IF;
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO campus_app', current_database());
END
$setup$;

GRANT USAGE ON SCHEMA public TO campus_app;
GRANT SELECT, INSERT (kind, item, place), UPDATE (resolved), DELETE
ON public.campus_reports TO campus_app;
GRANT USAGE ON SEQUENCE public.campus_reports_id_seq TO campus_app;

COMMIT;
SELECT count(*) AS saved_reports FROM public.campus_reports;
