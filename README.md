# 🚗 Anuncios de autos usados — análisis exploratorio

Aplicación interactiva en **Streamlit** para explorar anuncios de automóviles usados:
precios, kilometraje (odómetro), tipos de auto y la relación entre millas recorridas y precio.

## Qué hace
- Filtros por rango de precio y tipo de auto.
- KPIs: total de anuncios, precio promedio y mediano, odómetro promedio.
- Histograma del odómetro y dispersión odómetro vs precio (Plotly).
- Precio promedio por tipo de auto con tabla resumen.
- Conclusión automática con la correlación odómetro–precio.
- Descarga de los datos filtrados en CSV.

## Datos
Si colocas un archivo `vehicles_us.csv` junto a `app.py`, la app lo usa.
Si no existe, genera **datos de ejemplo** con semilla fija, para que el proyecto
corra en cualquier computadora sin archivos extra.

## Tecnologías
Python · Pandas · NumPy · Plotly Express · Streamlit

## Cómo ejecutarlo
```bash
git clone https://github.com/xanatperalta98/anuncios_de_autos.git
cd anuncios_de_autos
pip install -r requirements.txt
streamlit run app.py
```

## Qué demuestra este proyecto
Limpieza defensiva de datos (tipos numéricos, valores imposibles), análisis
exploratorio, visualización interactiva y comunicación de hallazgos con KPIs.
