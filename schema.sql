CREATE TABLE resource (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    publisher TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('Soil', 'Weather', 'Irrigation', 'Crop Models')),
    keywords TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE
);

CREATE INDEX resource_category ON resource(category);
CREATE VIRTUAL TABLE resource_search USING fts5(title, keywords, content='resource', content_rowid='id');

CREATE TRIGGER resource_insert AFTER INSERT ON resource BEGIN
    INSERT INTO resource_search(rowid, title, keywords) VALUES (new.id, new.title, new.keywords);
END;

CREATE TRIGGER resource_delete AFTER DELETE ON resource BEGIN
    INSERT INTO resource_search(resource_search, rowid, title, keywords)
    VALUES ('delete', old.id, old.title, old.keywords);
END;

CREATE TRIGGER resource_update AFTER UPDATE ON resource BEGIN
    INSERT INTO resource_search(resource_search, rowid, title, keywords)
    VALUES ('delete', old.id, old.title, old.keywords);
    INSERT INTO resource_search(rowid, title, keywords) VALUES (new.id, new.title, new.keywords);
END;
