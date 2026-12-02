"""Rol 5: interfaz Streamlit. Ejecutar: streamlit run app.py"""
import io
import cv2
import streamlit as st
import matplotlib.pyplot as plt
from PIL import Image
from zoomgs.mascara import cargar_imagen
from zoomgs.pipeline import ejecutar

st.set_page_config(page_title="Zoom 2x con Gauss-Seidel", layout="wide")
st.title("Variación 4: Zoom 2× sin pixelado (Gauss-Seidel)")

with st.sidebar:
    archivo = st.file_uploader("Foto (.png/.jpg)", type=["png", "jpg", "jpeg"])
    eps_s = st.select_slider("Tolerancia ε_s (%)", [1.0, 0.1, 0.01, 0.001], value=0.1)
    max_iter = st.number_input("max_iter", 1, 20000, 2000)
    vecinos = st.radio("Vecinos", [4, 8], horizontal=True)
    lado = st.slider("Lado máx. de la foto original (px)", 100, 600, 300, step=50)

if archivo:
    img = cargar_imagen(archivo.getvalue())
    s = lado / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if st.button("Ejecutar Gauss-Seidel", type="primary"):
        with st.spinner("Calculando..."):
            st.session_state["r"] = ejecutar(img, eps_s, int(max_iter), vecinos)

r = st.session_state.get("r")
if r:
    c1, c2, c3 = st.columns(3)
    c1.image(r["pequena"], caption=f"Foto pequeña {r['pequena'].shape[1]}×{r['pequena'].shape[0]}")
    c2.image(r["referencias"]["nearest"]["img"], caption="Zoom pixelado (INTER_NEAREST)")
    c3.image(r["resultado"], caption="Resultado Gauss-Seidel")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Iteraciones", r["iteraciones"])
    m2.metric("Tiempo (s)", f"{r['tiempo']:.2f}")
    m3.metric("MSE", f"{r['mse']:.2f}")
    m4.metric("PSNR (dB)", f"{r['psnr']:.2f}")
    st.table({"Método": ["Gauss-Seidel"] + list(r["referencias"]),
              "MSE": [round(r["mse"], 2)] + [round(d["mse"], 2) for d in r["referencias"].values()],
              "PSNR (dB)": [round(r["psnr"], 2)] + [round(d["psnr"], 2) for d in r["referencias"].values()]})
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.semilogy(range(1, len(r["historial"]) + 1), r["historial"])
    ax.axhline(eps_s, color="r", ls="--")
    ax.set_xlabel("Iteración k")
    ax.set_ylabel("ε_a,máx (%)")
    ax.grid(True)
    st.pyplot(fig)
    buf = io.BytesIO()
    Image.fromarray(r["resultado"]).save(buf, "PNG")
    st.download_button("Descargar imagen final", buf.getvalue(), "zoom_gauss_seidel.png", "image/png")
