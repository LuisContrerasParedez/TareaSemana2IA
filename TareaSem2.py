import pandas as pd
import numpy as np


ventas = pd.read_csv("ventas.csv")
devol = pd.read_csv("devoluciones.csv")

print("=== 1) VALIDACIÓN ===")
print("\n[VENTAS] shape:", ventas.shape)
print("[DEVOLUCIONES]  shape:", devol.shape)

print("\n[VENTAS] info:")
print(ventas.info())
print("\n[DEVOLUCIONES] info:")
print(devol.info())

print("\n[VENTAS] nulos por columna:")
print(ventas.isna().sum())
print("\n[DEVOLUCIONES ] nulos por columna:")
print(devol.isna().sum())

# =========================
# 2) Normalizar fechas + columnas tiempo
# =========================
print("\n=== 2) FECHAS + COLUMNAS DE TIEMPO ===")
ventas["fecha"] = pd.to_datetime(ventas["fecha"], errors="coerce")
devol["fecha_devolucion"] = pd.to_datetime(devol["fecha_devolucion"], errors="coerce")

ventas["anio"] = ventas["fecha"].dt.year
ventas["mes"] = ventas["fecha"].dt.month
ventas["dia_semana"] = ventas["fecha"].dt.day_name()

print("Fechas inválidas en ventas (NaT):", ventas["fecha"].isna().sum())
print("Fechas inválidas en devoluciones (NaT):", devol["fecha_devolucion"].isna().sum())

# =========================
# 3) Unir ventas con devoluciones
# =========================
print("\n=== 3) MERGE VENTAS + DEVOLUCIONES ===")

devol_por_factura = devol.groupby("factura_id", as_index=False)["monto_devuelto"].sum()
df = ventas.merge(devol_por_factura, on="factura_id", how="left")
df["monto_devuelto"] = df["monto_devuelto"].fillna(0)
df["fue_devolucion"] = (df["monto_devuelto"] > 0).astype(int)

print("Ventas devueltas:", df["fue_devolucion"].sum())

# =========================
# 4) Detectar anomalías
# =========================
print("\n=== 4) ANOMALÍAS ===")

anom = []

# A) ventas con monto_total <= 0
a = df.query("monto_total <= 0").copy()
a["tipo_anomalia"] = "venta_monto_total_no_positivo"
anom.append(a)

# B) devoluciones mayores que la venta
b = df.query("monto_devuelto > monto_total").copy()
b["tipo_anomalia"] = "devolucion_mayor_que_venta"
anom.append(b)

# C) facturas duplicadas en ventas
dup = ventas[ventas.duplicated("factura_id", keep=False)].copy()
dup["tipo_anomalia"] = "factura_duplicada_en_ventas"
anom.append(dup)

anomalias = pd.concat(anom, ignore_index=True)
anomalias = anomalias.drop_duplicates()

print("Total anomalías detectadas:", len(anomalias))
if len(anomalias) > 0:
    print(anomalias["tipo_anomalia"].value_counts())

# =========================
# 5) KPIs mensuales 
# =========================
print("\n=== 5) KPIs MENSUALES ===")

kpis = df.groupby(["anio", "mes"], as_index=False).agg(
    total_ventas=("monto_total", "sum"),
    total_devoluciones=("monto_devuelto", "sum"),
    facturas=("factura_id", "nunique"),
    facturas_con_devolucion=("fue_devolucion", "sum")
)

kpis["pct_devolucion_monto"] = np.where(
    kpis["total_ventas"] > 0,
    (kpis["total_devoluciones"] / kpis["total_ventas"]) * 100,
    np.nan
)

print("\nKPIs:")
print(kpis.head(10))

# Top 5 productos por mes (por monto_total)
top5_productos = (
    df.groupby(["anio", "mes", "producto"], as_index=False)
      .agg(total_ventas_producto=("monto_total", "sum"))
      .sort_values(["anio", "mes", "total_ventas_producto"], ascending=[True, True, False])
)

top5_productos["rank"] = top5_productos.groupby(["anio", "mes"])["total_ventas_producto"]\
                                       .rank(method="first", ascending=False)

top5_productos = top5_productos[top5_productos["rank"] <= 5].drop(columns=["rank"])

print("\nTop 5 productos por mes:")
print(top5_productos.head(15))

# =========================
# 6) Salida final: reporte_mensual.csv y anomalias.csv
# =========================
print("\n=== 6) EXPORTAR ===")
kpis.to_csv("reporte_mensual.csv", index=False)
anomalias.to_csv("anomalias.csv", index=False)
print("Generado: reporte_mensual.csv")
print("Generado: anomalias.csv")

# =========================
# 7) Top 10 clientes por devoluciones
# =========================
print("\n=== 7) TOP 10 CLIENTES POR DEVOLUCIONES ===")

top10_clientes_dev = (
    df.groupby("cliente_id", as_index=False)
      .agg(monto_devuelto_total=("monto_devuelto", "sum"),
           ventas_total=("monto_total", "sum"),
           facturas=("factura_id", "nunique"))
      .sort_values("monto_devuelto_total", ascending=False)
      .head(10)
)

print(top10_clientes_dev)

top10_clientes_dev.to_csv("top10_clientes_devoluciones.csv", index=False)
print("Generado: top10_clientes_devoluciones.csv")
