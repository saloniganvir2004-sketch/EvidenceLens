import csv
from pathlib import Path
from whoosh import index
from whoosh.fields import ID, KEYWORD, STORED, TEXT, Schema

BASE_DIR = Path(__file__).resolve().parent
REF_CSV = BASE_DIR / 'reference_data' / 'vaccine_fact_checks.csv'
INDEX_DIR = BASE_DIR / 'index_store'

SCHEMA = Schema(
    id=ID(stored=True, unique=True),
    claim=TEXT(stored=True),
    verdict=KEYWORD(stored=True, commas=True, lowercase=True),
    source=STORED,
    summary=TEXT(stored=True),
)


def build_index():
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    if index.exists_in(INDEX_DIR):
        ix = index.open_dir(INDEX_DIR)
    else:
        ix = index.create_in(INDEX_DIR, SCHEMA)

    writer = ix.writer()
    with REF_CSV.open(newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            writer.update_document(
                id=row['id'].strip(),
                claim=row['claim'].strip(),
                verdict=row['verdict'].strip(),
                source=row['source'].strip(),
                summary=row['summary'].strip(),
            )
    writer.commit()
    print(f'Built Whoosh index with data from {REF_CSV}')


if __name__ == '__main__':
    build_index()
