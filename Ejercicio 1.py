
import pandas as pd
import numpy as np

np.random.seed(42)

df = pd.DataFrame({
    "cliente_id": range(1,201),
    "edad": np.random.randint(18,70,200),
    "ingreso_mensual": np.random.randint(2500,20000,200),
    "compras_mes": np.random.randint(0,20,200),
    "categoria_favorita": np.random.choice(["Tech","Ropa","Hogar","Gaming"],200),
    "abandono": np.random.choice([0,1],200)
})

df.head()

cantidad = (df["ingreso_mensual"] > 10000).sum()
print("1 - Cuantos ganan mas de 10000: ",cantidad)

edad_prom = df.groupby("categoria_favorita")["edad"].mean().sort_values(ascending=False)
print("2 - Edad promedio: ",edad_prom)

compras_prom = df.groupby("categoria_favorita")["compras_mes"].mean().sort_values(ascending=False)
print("3 - Compras promedio")
print(compras_prom)
print("")

porc_abandono = df["abandono"].mean() * 100
print("4 - Porcentaje de abono general: ",porc_abandono)

edad_por_abandono = df.groupby("abandono")["edad"].mean()
print("5 - Relacion entre edad y abonos (Compracacion de pronedios): ", edad_por_abandono)

 
print("\nEjercicio 2:\n")
 
df["vip"] = ((df["ingreso_mensual"] > 15000) & (df["compras_mes"] > 10)).astype(int)
print("1) Clientes VIP:", df["vip"].sum())

df["Segmentacion_edad"] =pd.cut(
   df["edad"],
   bins=[17, 30, 50, 70],
   labels=["Joven", "Adulto", "Senior"]

)
print("\n2) Segmentación por edad:\n", df["Segmentacion_edad"].value_counts())


df["indice_actividad"] = df["compras_mes"] / df["edad"]
print("\n3) Índice de actividad:\n", df[["indice_actividad"]].describe())

df["riesgo_abandono"] = np.where(
    (df["abandono"] == 1) & (df["compras_mes"] < 5),
    "Alto",
    "Bajo"
)
print("\n4) Riesgo de abandono:\n", df["riesgo_abandono"].value_counts())


hallazgo1 = df.groupby("abandono")["compras_mes"].mean()
hallazgo2 = df.groupby("abandono")["edad"].mean()
hallazgo3 = df.groupby("abandono")["ingreso_mensual"].mean()


print("\n5) Hallazgos:\n")
print("\nPromedio de compras por abandono:\n", hallazgo1)
print("\nPromedio de edad por abandono:\n", hallazgo2)
print("\nPromedio de ingreso mensual por abandono:\n", hallazgo3)


import matplotlib.pyplot as plt

hallazgo1.index = ["No abandona", "Abandona"]
hallazgo2.index = ["No abandona", "Abandona"]
hallazgo3.index = ["No abandona", "Abandona"]

fig, axes = plt.subplots(1, 3, figsize=(15,5))

hallazgo1.plot(kind="bar", ax=axes[0], title="Compras")
hallazgo2.plot(kind="bar", ax=axes[1], title="Edad")
hallazgo3.plot(kind="bar", ax=axes[2], title="Ingreso")

plt.tight_layout()
plt.show()
