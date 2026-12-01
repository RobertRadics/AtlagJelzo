from __future__ import annotations
import argparse
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.pipeline import predict_student, run_full_analysis

def demo_predictions() -> None:
    print()
    print('=' * 60)
    print('Előrejelzés – pár példa (gyors check)')
    print('=' * 60)
    cases = [('Dolgozik, NEM duális', {'szak': 'Informatika', 'evfolyam': 2, 'tanulasi_orak_hetente': 8, 'jelenleti_arany': 0.55, 'elozo_atlag': 3.0, 'alvas_orak': 6.0, 'extra_tevekenyseg': 1, 'hazi_keszites_arany': 0.5, 'dolgozik': 1, 'dualis': 0, 'munkaorak_hetente': 20, 'munka_vesz_ido_tanulastol': 1}), ('Duális', {'szak': 'Informatika', 'evfolyam': 2, 'tanulasi_orak_hetente': 12, 'jelenleti_arany': 0.94, 'elozo_atlag': 3.2, 'alvas_orak': 7.0, 'extra_tevekenyseg': 1, 'hazi_keszites_arany': 0.7, 'dolgozik': 1, 'dualis': 1, 'munkaorak_hetente': 22, 'munka_vesz_ido_tanulastol': 0}), ('Nem dolgozik', {'szak': 'Matematika', 'evfolyam': 1, 'tanulasi_orak_hetente': 16, 'jelenleti_arany': 0.78, 'elozo_atlag': 3.8, 'alvas_orak': 7.5, 'extra_tevekenyseg': 0, 'hazi_keszites_arany': 0.85, 'dolgozik': 0, 'dualis': 0, 'munkaorak_hetente': 0, 'munka_vesz_ido_tanulastol': 0})]
    for title, values in cases:
        pred = predict_student(values)
        print(f'\n{title}')
        print(f"  átlag ~ {pred['predicted_atlag']}")
        print(f"  bukás? {('IGEN' if pred['bukas_veszely'] else 'nem')}")
        print(f"  p(bukás) = {pred['bukas_valoszinuseg']}")
        print(f"  stressz  = {pred['stressz_szint']}/10")
        for note in pred['notes']:
            print(f'  - {note}')

def main() -> None:
    parser = argparse.ArgumentParser(description='Gyors terminálos teszt')
    parser.add_argument('--adat', default='adat_1', choices=[f'adat_{i}' for i in range(1, 8)], help='CSV adathalmaz')
    parser.add_argument('--csak-elorejelzes', action='store_true', help='ha már lefutott az elemzés, csak a példákat nézi')
    args = parser.parse_args()
    if not args.csak_elorejelzes:
        print('elemzés indul...')
        result = run_full_analysis(dataset_id=args.adat)
        for line in result['logs']:
            print(line)
        print('\nábrák:', ROOT / 'results')
    demo_predictions()
    print('\nok. böngészőshöz: python app.py')
if __name__ == '__main__':
    main()
