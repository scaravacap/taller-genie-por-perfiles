"""Calcula las cifras de referencia de la guía a partir del generador (sin Spark)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datos import mundo, esquema  # noqa: E402


def track3(w):
    t = esquema.tablas_track3(w)
    pol, sin, cam, ase, cap, suc, prod = (t[k] for k in ("polizas", "siniestros", "campanas_mercadeo", "asesores", "capacitaciones", "sucursales", "productos"))
    r = {}
    r["filas"] = {k: len(v) for k, v in t.items()}
    r["polizas_por_ramo"] = pol.groupby("ramo").agg(polizas=("poliza_id", "count"), prima_prom=("prima_anual_cop", "mean")).round(0).astype(int).to_dict("index")
    r["cancelacion_por_canal"] = (pol.assign(c=(pol.estado == "Cancelada")).groupby("canal_venta").c.mean() * 100).round(1).to_dict()
    r["cancelacion_total"] = round((pol.estado == "Cancelada").mean() * 100, 1)
    r["siniestros_estado"] = sin.estado.value_counts().to_dict()
    r["dias_prom_ramo"] = sin.groupby("ramo").dias_resolucion.mean().round(1).to_dict()
    s2 = sin.drop(columns=["region"]).merge(pol[["poliza_id", "sucursal_id"]], on="poliza_id").merge(suc[["sucursal_id", "region"]], on="sucursal_id")
    r["dias_prom_region"] = s2.groupby("region").dias_resolucion.mean().round(1).sort_values(ascending=False).to_dict()
    g = cam.groupby("canal").agg(inv=("inversion_cop", "sum"), v=("polizas_vendidas", "sum"))
    r["costo_por_poliza_canal"] = (g.inv / g.v).round(0).sort_values().astype(int).to_dict()
    r["retencion_vs_adq"] = cam.groupby("objetivo").agg(campanas=("campana_id", "count"), cot=("cotizaciones", "sum"), vend=("polizas_vendidas", "sum")).to_dict("index")
    fin = cap[(cap.estado == "Finalizado")]
    r["aprob_modalidad"] = (fin.groupby("modalidad").resultado.apply(lambda s: (s == "Aprobado").mean() * 100)).round(1).to_dict()
    r["finalizadas"] = len(fin)
    ventas = pol[pol.asesor_id.notna()].groupby("asesor_id").size().rename("v")
    a = ase.merge(ventas, on="asesor_id", how="left").fillna({"v": 0})
    r["ventas_por_asesor_cert"] = a.groupby("certificado_ventas_consultivas").v.agg(["count", "mean"]).round(2).to_dict("index")
    no_apr = cap[cap.resultado.isin(["No aprobado", "No Aprobado"])]
    r["asesores_no_aprobaron_alguna"] = {"ambas_escrituras": int(no_apr.asesor_id.nunique()),
                                         "solo_No_aprobado": int(cap[cap.resultado == "No aprobado"].asesor_id.nunique()),
                                         "solo_No_Aprobado": int(cap[cap.resultado == "No Aprobado"].asesor_id.nunique())}
    r["tasa_pago"] = {"pagado_sobre_decididos": round((sin.estado == "Pagado").sum() / sin.estado.isin(["Pagado", "Rechazado", "Cerrado sin pago"]).sum() * 100, 1),
                      "pagado_sobre_pagado_o_rechazado": round((sin.estado == "Pagado").sum() / sin.estado.isin(["Pagado", "Rechazado"]).sum() * 100, 1),
                      "pagado_sobre_todos": round((sin.estado == "Pagado").mean() * 100, 1)}
    r["monto_pagado_prom"] = {"solo_pagados": round(sin[sin.estado == "Pagado"].monto_pagado_cop.mean()),
                              "con_ceros_no_en_revision": round(sin[sin.estado != "En revisión"].monto_pagado_cop.mean())}
    r["marca_antifraude"] = sin.marca_antifraude.value_counts(dropna=False).to_dict()
    r["clientes_distintos"] = int(pol.cliente_id.nunique())
    return r


def track2(w):
    raw, defectos = mundo.bronce_siniestros(w["siniestros"], w["polizas"], w["productos"], w["sucursales"])
    r = {"filas_bronce": len(raw), "defectos_sembrados": defectos, "ids_unicos": int(raw.id_siniestro.nunique())}
    fo = raw.fecha_ocurrencia.map(mundo._parse_fecha)
    fc = raw.fecha_cierre.map(lambda x: mundo._parse_fecha(x) if isinstance(x, str) else pd.NaT)
    bad_cierre = raw[(fc < fo)].id_siniestro.nunique()
    sinpol = raw[raw.poliza_id.str.strip().str.upper() == "SIN-POLIZA"].id_siniestro.nunique()
    malos = set(raw[(fc < fo)].id_siniestro) | set(raw[raw.poliza_id.str.strip().str.upper() == "SIN-POLIZA"].id_siniestro)
    r["ids_con_cierre_imposible"] = int(bad_cierre)
    r["ids_sin_poliza"] = int(sinpol)
    r["ids_a_cuarentena"] = len(malos)
    r["ids_limpios"] = r["ids_unicos"] - len(malos)
    limpio = w["siniestros"][~w["siniestros"].siniestro_id.isin(malos)]
    r["plata_estados"] = limpio.estado.value_counts().to_dict()
    def monto(x):
        if not isinstance(x, str) or x.strip() in ("", "-", "N/A", "NULL"):
            return np.nan
        return float(x.replace("$", "").replace(" ", "").replace(",00", "").replace(".", ""))
    uniq = raw.drop_duplicates("id_siniestro")
    uniq = uniq[~uniq.id_siniestro.isin(malos)]
    r["plata_filas"] = len(uniq)
    r["plata_monto_pagado_total"] = int(uniq.monto_pagado.map(monto).sum())
    r["plata_monto_reclamado_total"] = int(uniq.monto_reclamado.map(monto).sum())
    r["plata_monto_reclamado_nulos"] = int(uniq.monto_reclamado.map(monto).isna().sum())
    r["plata_pagado_nulos"] = int(uniq.monto_pagado.map(monto).isna().sum())
    r["plata_tasa_pago"] = round(float((limpio.estado == "Pagado").sum() / limpio.estado.isin(["Pagado", "Rechazado", "Cerrado sin pago"]).sum() * 100), 1)
    r["plata_ramos"] = limpio.ramo.value_counts().to_dict()
    r["ciudades_distintas_en_crudo"] = int(raw.ciudad.nunique())
    r["ramos_distintos_en_crudo"] = int(raw.ramo.nunique())
    r["estados_distintos_en_crudo"] = int(raw.estado.nunique(dropna=True))
    return r


def track1(w):
    p, s, rd = w["polizas"], w["siniestros"], w["recaudo_diario"]
    r = {"filas": {"clientes": len(w["clientes"]), "polizas": len(p), "siniestros": len(s), "recaudo_diario": len(rd), "sucursales": len(w["sucursales"]), "productos": len(w["productos"])}}
    r["etiquetadas"] = int(p.cancelada_12m.notna().sum())
    r["sin_etiqueta"] = int(p.cancelada_12m.isna().sum())
    r["tasa_cancelacion_12m"] = round(p.cancelada_12m.mean() * 100, 1)
    r["fraude_confirmado_pct"] = round(s.fraude_confirmado.mean() * 100, 2)
    r["recaudo_total_mm"] = round(rd.recaudo_cop.sum() / 1e6)
    ant = rd[(rd.region == "Antioquia") & (rd.ramo == "Autos")]
    r["antioquia_autos_dias"] = len(ant)
    return r


if __name__ == "__main__":
    w = mundo.construir()
    out = {"track1": track1(w), "track2": track2(w), "track3": track3(w)}
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
