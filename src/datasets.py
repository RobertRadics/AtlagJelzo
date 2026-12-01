from __future__ import annotations
from pathlib import Path
DATA_DIR = Path(__file__).resolve().parents[1] / 'data'
DATASETS = [{'id': 'adat_1', 'file': 'hallgatok_altalanos.csv', 'title': 'Adathalmaz 1', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_2', 'file': 'hallgatok_sok_dolgozo.csv', 'title': 'Adathalmaz 2', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_3', 'file': 'hallgatok_dualis.csv', 'title': 'Adathalmaz 3', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_4', 'file': 'hallgatok_kis_evfolyam.csv', 'title': 'Adathalmaz 4', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_5', 'file': 'hallgatok_05.csv', 'title': 'Adathalmaz 5', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_6', 'file': 'hallgatok_06.csv', 'title': 'Adathalmaz 6', 'blurb': 'Véletlenszerű hallgatói adatok.'}, {'id': 'adat_7', 'file': 'hallgatok_07.csv', 'title': 'Adathalmaz 7', 'blurb': 'Véletlenszerű hallgatói adatok.'}]
DEFAULT_DATASET_ID = 'adat_1'

def get_dataset(dataset_id: str | None) -> dict:
    wanted = dataset_id or DEFAULT_DATASET_ID
    legacy = {'altalanos': 'adat_1', 'sok_dolgozo': 'adat_2', 'dualis_hangsuly': 'adat_3', 'kis_evfolyam': 'adat_4'}
    wanted = legacy.get(wanted, wanted)
    for item in DATASETS:
        if item['id'] == wanted:
            return item
    raise ValueError(f'Ismeretlen adathalmaz: {wanted}')

def dataset_path(dataset_id: str | None) -> Path:
    meta = get_dataset(dataset_id)
    return DATA_DIR / meta['file']

def list_datasets() -> list[dict]:
    out = []
    for item in DATASETS:
        path = DATA_DIR / item['file']
        out.append({**item, 'exists': path.exists(), 'rows': _count_rows(path) if path.exists() else 0})
    return out

def _count_rows(path: Path) -> int:
    with path.open('r', encoding='utf-8') as f:
        return max(0, sum((1 for _ in f)) - 1)
