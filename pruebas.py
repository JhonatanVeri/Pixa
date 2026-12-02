"""Rol 4: pruebas obligatorias. Uso: python pruebas.py foto1.png foto2.jpg"""
import sys
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from zoomgs.mascara import cargar_imagen
from zoomgs.pipeline import ejecutar

rutas = sys.argv[1:]
filas = []
os.makedirs("resultados", exist_ok=True)
for ruta in rutas:
    img = cargar_imagen(ruta)
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    plt.figure(figsize=(6, 4))
    for vec in (4, 8):
        for eps in (1.0, 0.1, 0.01):
            r = ejecutar(img, eps_s=eps, max_iter=5000, vecinos=vec)
            filas.append(dict(imagen=nombre, metodo=f"GS {vec} vecinos", eps_s=eps,
                              iteraciones=r["iteraciones"], tiempo_s=round(r["tiempo"], 3),
                              MSE=round(r["mse"], 3), PSNR=round(r["psnr"], 2)))
            plt.semilogy(r["historial"], label=f"{vec} vec, eps_s={eps}%")
    for m, d in r["referencias"].items():
        filas.append(dict(imagen=nombre, metodo=m, eps_s="-", iteraciones="-", tiempo_s="-",
                          MSE=round(d["mse"], 3), PSNR=round(d["psnr"], 2)))
    plt.xlabel("Iteracion k")
    plt.ylabel("eps_a,max (%)")
    plt.title(nombre)
    plt.legend(fontsize=7)
    plt.grid(True)
    plt.savefig(f"resultados/convergencia_{nombre}.png", dpi=120, bbox_inches="tight")
    plt.close()
df = pd.DataFrame(filas)
print(df.to_string(index=False))
df.to_csv("resultados/tabla_pruebas.csv", index=False)
