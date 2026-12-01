from __future__ import annotations

def estimate_stress(alvas_orak: float, munkaorak_hetente: float=0.0, tanulasi_orak_hetente: float=0.0, munka_vesz_ido_tanulastol: int | bool=0, dualis: int | bool=0, extra_tevekenyseg: float=0.0, hazi_keszites_arany: float=0.75, jelenleti_arany: float=0.8, elozo_atlag: float=3.4, evfolyam: int=2, base: float=3.0) -> float:
    sleep_pressure = max(0.0, 7.5 - float(alvas_orak)) * 0.85
    work_pressure = float(munkaorak_hetente) / 32.0 * 2.8
    steal = 1.15 if munka_vesz_ido_tanulastol else 0.0
    extra_pressure = float(extra_tevekenyseg) / 3.0 * 1.0
    homework_lag = max(0.0, 0.75 - float(hazi_keszites_arany)) * 2.0
    combined_conflict = 0.0
    if float(munkaorak_hetente) > 0:
        combined = float(munkaorak_hetente) + float(tanulasi_orak_hetente)
        combined_conflict = max(0.0, combined - 36.0) / 18.0 * 1.6
    attendance_gap = 0.0
    if dualis:
        attendance_gap = max(0.0, 0.9 - float(jelenleti_arany)) * 2.8
    grade_pressure = max(0.0, 3.2 - float(elozo_atlag)) * 0.55
    year_pressure = max(0, int(evfolyam) - 1) * 0.2
    dual_structure = -0.3 if dualis else 0.0
    stress = float(base) + sleep_pressure + work_pressure + steal + extra_pressure + homework_lag + combined_conflict + attendance_gap + grade_pressure + year_pressure + dual_structure
    return round(min(10.0, max(1.0, stress)), 1)

def stress_explanation(values: dict, stress: float) -> str:
    parts = []
    if float(values.get('alvas_orak', 7.5)) < 6.5:
        parts.append('kevesebb alvás')
    if float(values.get('munkaorak_hetente', 0)) >= 16:
        parts.append('több munkaóra')
    if values.get('munka_vesz_ido_tanulastol'):
        parts.append('a munka elveszi a tanulást')
    if float(values.get('munkaorak_hetente', 0)) > 0 and float(values.get('tanulasi_orak_hetente', 0)) + float(values.get('munkaorak_hetente', 0)) > 36:
        parts.append('munka és tanulás együtt túl sok')
    if int(values.get('extra_tevekenyseg', 0)) >= 2:
        parts.append('sok extra tevékenység')
    if float(values.get('hazi_keszites_arany', 1)) < 0.6:
        parts.append('lemaradás a házifeladatokkal')
    if values.get('dualis') and float(values.get('jelenleti_arany', 1)) < 0.9:
        parts.append('kötelező előadás + gyengébb jelenlét')
    if float(values.get('elozo_atlag', 5)) < 3.0:
        parts.append('gyengébb előző átlag')
    if int(values.get('evfolyam', 1)) >= 3:
        parts.append('felsőbb évfolyam')
    if not parts:
        return f'Becsült stressz: {stress}/10 (viszonylag oké).'
    return f"Becsült stressz: {stress}/10 – többek közt: {', '.join(parts)}."
