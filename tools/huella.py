"""Huella de las tablas generadas: sirve para comprobar que dos entornos producen exactamente los mismos datos."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd  # noqa: E402

from datos import mundo  # noqa: E402


def huella(df):
    return hashlib.md5(df.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8")).hexdigest()[:10]


if __name__ == "__main__":
    w = mundo.construir()
    print("pandas", pd.__version__)
    for k, df in w.items():
        print(f"{k:16s} {len(df):7d} {huella(df)}")
    raw, defectos = mundo.bronce_siniestros(w["siniestros"], w["polizas"], w["productos"], w["sucursales"])
    print(f"{'siniestros_raw':16s} {len(raw):7d} {huella(raw)}")
