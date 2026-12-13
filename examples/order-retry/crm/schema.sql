CREATE TABLE delivery (
  ref text PRIMARY KEY,
  parent text REFERENCES delivery(ref),
  status text NOT NULL DEFAULT 'queued' CHECK(status IN ('queued','working','review','sent')),
  attempt integer NOT NULL DEFAULT 0, expires timestamptz, issue text
);
CREATE VIEW exceptions AS SELECT ref,attempt,issue FROM delivery WHERE status='review';
