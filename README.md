# INR

Assignment 2 supports a dissertation on adaptive agricultural decision support using environmental data. The SQLite database catalogs 20 electronic resources and indexes titles and curated keywords for phrase and Boolean search.

Open `agriculture.sqlite` using an SQLite viewer with FTS5 support, or run these commands from this folder with Python 3 built with SQLite FTS5:

```sh
python3 run.py build
python3 run.py database
python3 run.py search
python3 run.py categories
python3 run.py cluster
```

`schema.sql` defines the table, category index, and synchronized search index. `resources.csv` contains the source URLs and metadata. The clustering example uses ten separate demonstration texts.
