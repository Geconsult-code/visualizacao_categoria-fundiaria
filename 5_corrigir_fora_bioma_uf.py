"""
5_corrigir_fora_bioma_uf.py - Visualização v2.0.0: peças com Bioma/UF = 'FORA' (além do limite IBGE: costa, estuários,
ilhas) recebem o bioma e a UF do polígono IBGE mais próximo (distância em Albers IBGE). Só os campos Bioma e UF
mudam; geometria e área ficam iguais. Grava um CSV com fid, valores antigos e novos e a distância (para desfazer).

Uso (Python do QGIS ou qualquer Python com osgeo + shapely):
  python 5_corrigir_fora_bioma_uf.py <Planaveg_2026_Categorias_Visualizacao.gpkg> <IBGE_Limite_Biomas.gpkg> <IBGE_Limite_Estados.gpkg> <saida.csv> [--aplicar]
Sem --aplicar só simula.
"""
import csv
import sys
import time

import numpy as np
import shapely
from osgeo import ogr, osr

ogr.UseExceptions()
ALBERS_WKT = ('PROJCS["IBGE_South_America_Albers_Equal_Area_Conic",GEOGCS["GCS_SIRGAS_2000",DATUM["D_SIRGAS_2000",'
              'SPHEROID["GRS_1980",6378137.0,298.257222101]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],'
              'PROJECTION["Albers"],PARAMETER["False_Easting",0.0],PARAMETER["False_Northing",0.0],'
              'PARAMETER["Central_Meridian",-54.0],PARAMETER["Standard_Parallel_1",-2.0],PARAMETER["Standard_Parallel_2",-22.0],'
              'PARAMETER["Latitude_Of_Origin",-12.0],UNIT["Meter",1.0]]')
BIOMA_NOME = {"AMAZÔNIA": "Amazônia", "AMAZONIA": "Amazônia", "CAATINGA": "Caatinga", "CERRADO": "Cerrado",
              "MATA ATLÂNTICA": "Mata Atlântica", "MATA ATLANTICA": "Mata Atlântica", "PAMPA": "Pampa", "PANTANAL": "Pantanal"}


def log(m):
    print(time.strftime("%H:%M:%S ") + m, flush=True)


def carregar(arq, campo_candidatos):
    ds = ogr.Open(arq)
    lyr = ds.GetLayer(0)
    d = lyr.GetLayerDefn()
    nomes = [d.GetFieldDefn(i).GetName() for i in range(d.GetFieldCount())]
    campo = next(c for c in campo_candidatos if c in nomes)
    alb = osr.SpatialReference(); alb.ImportFromWkt(ALBERS_WKT); alb.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    src = lyr.GetSpatialRef(); src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    tr = osr.CoordinateTransformation(src, alb)
    geoms, vals = [], []
    for f in lyr:
        g = f.GetGeometryRef().Clone(); g.Transform(tr)
        geoms.append(shapely.from_wkb(bytes(g.ExportToWkb()))); vals.append(f.GetField(campo))
    log(f"{arq}: {len(geoms)} polígonos, campo {campo}")
    return np.array(geoms, dtype=object), vals, campo


def mais_proximo(g, geoms, vals, raio=(5e3, 25e3, 100e3, 500e3)):
    """Valor do polígono mais próximo; recorta os polígonos por uma caixa em volta da peça (rápido)."""
    x0, y0, x1, y1 = g.bounds
    for r in raio:
        cx = shapely.clip_by_rect(geoms, x0 - r, y0 - r, x1 + r, y1 + r)
        ok = ~shapely.is_empty(cx)
        if ok.any():
            d = shapely.distance(g, cx[ok])
            k = int(np.argmin(d))
            if d[k] <= r:   # dentro do raio: nada fora da caixa pode estar mais perto
                return vals[np.flatnonzero(ok)[k]], float(d[k])
    d = shapely.distance(g, geoms)
    k = int(np.argmin(d))
    return vals[k], float(d[k])


def main():
    viz, biomas, estados, saida = sys.argv[1:5]
    aplicar = "--aplicar" in sys.argv
    gb, vb, _ = carregar(biomas, ["Bioma", "bioma", "NOME", "nome", "NM_BIOMA", "nm_bioma"])
    vb = [BIOMA_NOME.get(str(v).strip().upper(), str(v).strip()) for v in vb]
    gu, vu, _ = carregar(estados, ["SIGLA_UF", "sigla_uf", "SIGLA"])
    shapely.prepare(gb); shapely.prepare(gu)
    ds = ogr.Open(viz, 1 if aplicar else 0)
    linhas = []
    for i in range(ds.GetLayerCount()):
        lyr = ds.GetLayer(i)
        lyr.SetAttributeFilter("Bioma = 'FORA' OR UF = 'FORA'")
        feats = [(f.GetFID(), f.GetField("Bioma"), f.GetField("UF"), f.GetField("Area_ha"),
                  shapely.from_wkb(bytes(f.GetGeometryRef().ExportToWkb()))) for f in lyr]
        lyr.SetAttributeFilter(None)
        log(f"{lyr.GetName()}: {len(feats)} peças FORA, {sum(x[3] for x in feats):,.3f} ha")
        if aplicar:
            ds.StartTransaction()
        for fid, b0, u0, a, g in feats:
            b1, db = (mais_proximo(g, gb, vb) if b0 == "FORA" else (b0, 0.0))
            u1, du = (mais_proximo(g, gu, vu) if u0 == "FORA" else (u0, 0.0))
            linhas.append(dict(camada=lyr.GetName(), fid=fid, area_ha=a, bioma_antes=b0, bioma_depois=b1,
                               dist_bioma_m=round(db, 1), uf_antes=u0, uf_depois=u1, dist_uf_m=round(du, 1)))
            if aplicar:
                f = lyr.GetFeature(fid)
                f.SetField("Bioma", b1); f.SetField("UF", u1)
                lyr.SetFeature(f)
        if aplicar:
            ds.CommitTransaction()
    ds = None
    with open(saida, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0]), delimiter=";")
        w.writeheader(); w.writerows(linhas)
    log(f"{'APLICADO' if aplicar else 'SIMULAÇÃO'}: {len(linhas)} peças; CSV {saida}")


if __name__ == "__main__":
    main()
