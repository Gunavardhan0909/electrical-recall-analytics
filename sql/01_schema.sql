PRAGMA foreign_keys=ON;
CREATE TABLE family(family TEXT PRIMARY KEY);
CREATE TABLE notice(
 notice_id TEXT PRIMARY KEY, published TEXT NOT NULL, year INTEGER CHECK(year BETWEEN 2023 AND 2025),
 product TEXT NOT NULL, heading TEXT NOT NULL, hazard TEXT NOT NULL, description TEXT, units_text TEXT,
 incident_text TEXT, remedy_text TEXT, origin TEXT, family TEXT REFERENCES family, decision TEXT NOT NULL,
 in_scope INTEGER CHECK(in_scope IN (0,1)), heat_fire INTEGER CHECK(heat_fire IN (0,1)),
 shock INTEGER CHECK(shock IN (0,1)), ingestion INTEGER CHECK(ingestion IN (0,1)),
 alert_only INTEGER,battery_ingestion INTEGER,followup INTEGER CHECK(followup IN (0,1)), source_record INTEGER UNIQUE,
 CHECK(in_scope=(family<>'Outside')), CHECK(year=CAST(substr(published,1,4) AS INT)));
CREATE INDEX period_family ON notice(year,family);
CREATE TABLE remedy(notice_id TEXT REFERENCES notice,action TEXT NOT NULL,PRIMARY KEY(notice_id,action));
CREATE TABLE revision(notice_id TEXT PRIMARY KEY REFERENCES notice,earlier_id TEXT NOT NULL REFERENCES notice,link_type TEXT,evidence TEXT,CHECK(earlier_id<>notice_id));
CREATE TABLE progress(notice_id TEXT PRIMARY KEY, mpr_date TEXT,affected INTEGER, at_factory INTEGER, at_distributor INTEGER,
 at_retail INTEGER, at_consumer INTEGER, corrected INTEGER,consumer_pct REAL,total_pct REAL,as_of TEXT NOT NULL,
 CHECK(corrected<=affected), CHECK(consumer_pct BETWEEN 0 AND 1), CHECK(total_pct BETWEEN 0 AND 1));
CREATE TABLE score(notice_id TEXT PRIMARY KEY REFERENCES notice,literal INTEGER,glossary INTEGER,score REAL CHECK(score BETWEEN 0 AND 1),
 model INTEGER,combined INTEGER,full_text INTEGER,threshold REAL);
