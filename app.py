"""Análisis de anuncios de autos usados con Streamlit.

Si existe `vehicles_us.csv` junto a este archivo, la app lo usa.
Si no existe, genera datos de ejemplo para que el proyecto corra
en cualquier computadora sin archivos extra.
"""
import os

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Anuncios de autos usados", page_icon="🚗", layout="wide")


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    ruta = os.path.join(os.path.dirname(__file__), "vehicles_us.csv")
    if os.path.exists(ruta):
        datos = pd.read_csv(ruta)
        st.sidebar.success("Usando vehicles_us.csv")
    else:
        st.sidebar.info("Sin vehicles_us.csv: usando datos de ejemplo")
        rng = np.random.default_rng(42)
        n = 800
        modelos = rng.choice(
            ["sedan", "suv", "pickup", "hatchback", "coupe"], size=n,
            p=[0.34, 0.30, 0.18, 0.12, 0.06],
        )
        anio = rng.integers(2008, 2025, size=n)
        odometro = np.clip((2025 - anio) * rng.normal(14000, 4500, size=n), 500, None)
        base = pd.Series(modelos).map(
            {"sedan": 15000, "suv": 22000, "pickup": 26000, "hatchback": 12000, "coupe": 24000}
        ).to_numpy()
        precio = np.clip(base - odometro * 0.045 + rng.normal(0, 2200, size=n), 800, None)
        datos = pd.DataFrame(
            {
                "price": precio.round(0),
                "model_year": anio,
                "type": modelos,
                "odometer": odometro.round(0),
                "condition": rng.choice(
                    ["excelente", "bueno", "regular"], size=n, p=[0.35, 0.45, 0.20]
                ),
                "fuel": rng.choice(["gasolina", "diésel", "híbrido"], size=n, p=[0.82, 0.10, 0.08]),
            }
        )

    # Limpieza mínima y defensiva: tipos numéricos y sin precios imposibles.
    for col in ["price", "odometer", "model_year"]:
        if col in datos.columns:
            datos[col] = pd.to_numeric(datos[col], errors="coerce")
    datos = datos.dropna(subset=["price", "odometer"])
    datos = datos[(datos["price"] > 0) & (datos["odometer"] >= 0)]
    return datos


datos = cargar_datos()

st.title("🚗 Análisis de anuncios de autos usados")
st.caption("Explora precios, kilometraje y tipos de auto para detectar patrones de mercado.")

# --- Filtros ---
st.sidebar.header("Filtros")
precio_min, precio_max = int(datos["price"].min()), int(datos["price"].max())
rango_precio = st.sidebar.slider(
    "Rango de precio (USD)", precio_min, precio_max, (precio_min, precio_max)
)
filtrados = datos[datos["price"].between(*rango_precio)]
if "type" in datos.columns:
    tipos = sorted(datos["type"].dropna().unique())
    seleccion = st.sidebar.multiselect("Tipo de auto", tipos, default=tipos)
    filtrados = filtrados[filtrados["type"].isin(seleccion)]

# --- KPIs ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Anuncios", f"{len(filtrados):,}")
c2.metric("Precio promedio", f"${filtrados['price'].mean():,.0f}")
c3.metric("Precio mediano", f"${filtrados['price'].median():,.0f}")
c4.metric("Odómetro promedio", f"{filtrados['odometer'].mean():,.0f} mi")

# --- Gráficas ---
col_izq, col_der = st.columns(2)
with col_izq:
    st.subheader("Distribución del odómetro")
    st.plotly_chart(
        px.histogram(filtrados, x="odometer", nbins=40,
                     labels={"odometer": "Odómetro (millas)", "count": "Anuncios"}),
        use_container_width=True,
    )
with col_der:
    st.subheader("Odómetro vs precio")
    color = "type" if "type" in filtrados.columns else None
    st.plotly_chart(
        px.scatter(filtrados, x="odometer", y="price", color=color, opacity=0.55,
                   labels={"odometer": "Odómetro (millas)", "price": "Precio (USD)", "type": "Tipo"}),
        use_container_width=True,
    )

if "type" in filtrados.columns:
    st.subheader("Precio promedio por tipo de auto")
    resumen = (
        filtrados.groupby("type", as_index=False)
        .agg(anuncios=("price", "size"), precio_promedio=("price", "mean"),
             odometro_promedio=("odometer", "mean"))
        .sort_values("precio_promedio", ascending=False)
    )
    st.plotly_chart(
        px.bar(resumen, x="type", y="precio_promedio",
               labels={"type": "Tipo", "precio_promedio": "Precio promedio (USD)"}),
        use_container_width=True,
    )
    st.dataframe(resumen.style.format(
        {"precio_promedio": "${:,.0f}", "odometro_promedio": "{:,.0f}"}),
        use_container_width=True,
    )

st.subheader("Conclusiones rápidas")
correlacion = filtrados["odometer"].corr(filtrados["price"])
st.write(
    f"- La correlación odómetro–precio es **{correlacion:.2f}**: "
    + ("a más millas, menor precio, como se espera en autos usados."
       if correlacion < -0.2 else "la relación es débil en esta muestra.")
)
st.write("- Usa los filtros de la izquierda para comparar tipos de auto y rangos de precio.")
st.download_button(
    "Descargar datos filtrados (CSV)",
    filtrados.to_csv(index=False).encode("utf-8"),
    file_name="anuncios_filtrados.csv",
    mime="text/csv",
)
