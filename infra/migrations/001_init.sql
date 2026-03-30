CREATE TABLE IF NOT EXISTS marketing_events (
  id SERIAL PRIMARY KEY,
  lead_email TEXT NOT NULL,
  campaign TEXT NOT NULL,
  variant TEXT NOT NULL,
  event_type TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
