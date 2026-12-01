from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.pipeline import run_full_analysis

def main() -> None:
    result = run_full_analysis()
    for line in result['logs']:
        print(line)
    print()
    print('kész')
    print('ábrák ide kerültek:', ROOT / 'results')
if __name__ == '__main__':
    main()
