# PROYECTO FINAL: ETL INTEGRADOR MAESTRO
# Estudiante: Yari Ruiz
# Objetivo: Consolidar TODAS las fuentes de datos (10 registros c/u)

import pandas as pd
import sqlite3
import requests
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
import matplotlib.pyplot as plt
import time
import os
from datetime import datetime

print("🚀 PROYECTO FINAL: ETL INTEGRADOR MAESTRO")
print("=" * 50)

# ============================================================================
# 📄 FUENTE 1: CSV (10 registros)
# ============================================================================
print("\n📄 FUENTE 1: CSV - Extrayendo 10 registros...")

# Datos CSV simplificados
csv_data = {
    'id': range(1, 11),
    'nombre': [f'Producto_{i}' for i in range(1, 11)],
    'categoria': ['Tech', 'Libro', 'Software', 'Hardware', 'Curso'] * 2,
    'precio': [29.99, 49.99, 79.99, 99.99, 149.99] * 2,
    'origen': ['CSV'] * 10,
    'fecha_registro': ['2024-10-05'] * 10
}

df_csv = pd.DataFrame(csv_data)
print(f"  ✅ CSV: {len(df_csv)} registros extraídos")

# ============================================================================
# 🌐 FUENTE 2: API (10 registros)
# ============================================================================
print("\n🌐 FUENTE 2: API - Extrayendo 10 registros...")

def extraer_api_limitada():
    """Simular API con 10 registros"""
    api_data = []
    for i in range(1, 11):
        api_data.append({
            'id': i + 100,  # IDs diferentes
            'nombre': f'API_Item_{i}',
            'categoria': ['Digital', 'Service', 'Cloud', 'Mobile', 'Web'][i % 5],
            'precio': round(25.99 + (i * 15.50), 2),
            'origen': 'API',
            'fecha_registro': '2024-10-05'
        })
    return api_data

api_registros = extraer_api_limitada()
df_api = pd.DataFrame(api_registros)
print(f"  ✅ API: {len(df_api)} registros extraídos")

# ============================================================================
# 🗄️ FUENTE 3: BASE DE DATOS (10 registros)
# ============================================================================
print("\n🗄️ FUENTE 3: BASE DE DATOS - Extrayendo 10 registros...")

try:
    # Conectar a BD secreta
    db_path = "../db_libros/catalogo_libros.db"
    if not os.path.exists(db_path):
        db_path = "db_libros/catalogo_libros.db"
    
    conn = sqlite3.connect(db_path)
    
    # Extraer solo 10 libros
    query_bd = """
    SELECT id, titulo as nombre, categoria, precio, 'BD' as origen, 
           '2024-10-05' as fecha_registro
    FROM libros 
    LIMIT 10
    """
    
    df_bd = pd.read_sql_query(query_bd, conn)
    df_bd['id'] = df_bd['id'] + 200  # IDs únicos
    conn.close()
    
    print(f"  ✅ BD: {len(df_bd)} registros extraídos")
    
except Exception as e:
    print(f"  ⚠️ BD no disponible: {e}")
    # Datos alternativos si falla la BD
    bd_data = {
        'id': range(201, 211),
        'nombre': [f'BD_Libro_{i}' for i in range(1, 11)],
        'categoria': ['Literatura', 'Ciencia', 'Tech', 'Historia', 'Arte'] * 2,
        'precio': [15.99, 25.99, 35.99, 45.99, 55.99] * 2,
        'origen': ['BD'] * 10,
        'fecha_registro': ['2024-10-05'] * 10
    }
    df_bd = pd.DataFrame(bd_data)
    print(f"  ✅ BD (simulada): {len(df_bd)} registros extraídos")

# ============================================================================
# 🕷️ FUENTE 4: WEB SCRAPING (10 registros)
# ============================================================================
print("\n🕷️ FUENTE 4: WEB SCRAPING - Extrayendo 10 registros...")

def scraping_limitado():
    """Scrapear solo 10 libros"""
    
    if not BS4_AVAILABLE:
        print("    ⚠️ BeautifulSoup no disponible, usando datos simulados")
        return []
    
    url = "https://books.toscrape.com/catalogue/page-1.html"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, "html.parser")
            books = soup.find_all("article", class_="product_pod")[:10]  # Solo 10
            
            scraping_data = []
            for i, book in enumerate(books, 1):
                try:
                    h3 = book.find("h3")
                    title = h3.find("a")["title"] if h3 and h3.find("a") else f"Libro_{i}"
                    
                    price_element = book.find("p", class_="price_color")
                    if price_element:
                        price = float(price_element.text.replace("£", ""))
                    else:
                        price = 20.99 + i
                    
                    scraping_data.append({
                        'id': 300 + i,
                        'nombre': title[:30] + "..." if len(title) > 30 else title,
                        'categoria': 'Libro',
                        'precio': price,
                        'origen': 'Web Scraping',
                        'fecha_registro': '2024-10-05'
                    })
                except:
                    continue
            
            return scraping_data
        else:
            return []
    except:
        return []

scraping_registros = scraping_limitado()

if scraping_registros:
    df_scraping = pd.DataFrame(scraping_registros)
    print(f"  ✅ Web Scraping: {len(df_scraping)} registros extraídos")
else:
    # Datos alternativos si falla el scraping
    scraping_data = {
        'id': range(301, 311),
        'nombre': [f'Web_Libro_{i}' for i in range(1, 11)],
        'categoria': ['Libro'] * 10,
        'precio': [12.99 + i for i in range(10)],
        'origen': ['Web Scraping'] * 10,
        'fecha_registro': ['2024-10-05'] * 10
    }
    df_scraping = pd.DataFrame(scraping_data)
    print(f"  ✅ Web Scraping (simulado): {len(df_scraping)} registros extraídos")

# ============================================================================
# 🔄 TRANSFORM: CONSOLIDACIÓN MAESTRA
# ============================================================================
print(f"\n🔄 TRANSFORM - Consolidando todas las fuentes...")

# Unificar todos los DataFrames
df_consolidado = pd.concat([df_csv, df_api, df_bd, df_scraping], ignore_index=True)

print(f"  📊 Total registros consolidados: {len(df_consolidado)}")
print(f"  📋 Columnas: {list(df_consolidado.columns)}")
print(f"  🔍 Fuentes: {df_consolidado['origen'].value_counts().to_dict()}")

# Estadísticas generales
print(f"\n📈 Estadísticas consolidadas:")
print(f"  💰 Precio promedio: ${df_consolidado['precio'].mean():.2f}")
print(f"  💰 Rango precios: ${df_consolidado['precio'].min():.2f} - ${df_consolidado['precio'].max():.2f}")
print(f"  🏷️ Categorías únicas: {df_consolidado['categoria'].nunique()}")

# ============================================================================
# 📊 LOAD: DASHBOARD MAESTRO
# ============================================================================
print(f"\n📊 LOAD - Creando Dashboard Maestro...")

plt.figure(figsize=(16, 10))

# Gráfico 1: Registros por fuente
plt.subplot(2, 3, 1)
df_consolidado['origen'].value_counts().plot(kind='bar', color=['skyblue', 'lightgreen', 'coral', 'gold'])
plt.title('Registros por Fuente de Datos')
plt.ylabel('Cantidad')
plt.xticks(rotation=45)

# Gráfico 2: Distribución de precios
plt.subplot(2, 3, 2)
df_consolidado['precio'].hist(bins=15, color='lightcoral', alpha=0.7)
plt.title('Distribución de Precios (Todas las Fuentes)')
plt.xlabel('Precio ($)')
plt.ylabel('Frecuencia')

# Gráfico 3: Precio promedio por origen
plt.subplot(2, 3, 3)
precio_por_origen = df_consolidado.groupby('origen')['precio'].mean()
precio_por_origen.plot(kind='bar', color='purple')
plt.title('Precio Promedio por Origen')
plt.ylabel('Precio Promedio ($)')
plt.xticks(rotation=45)

# Gráfico 4: Categorías más frecuentes
plt.subplot(2, 3, 4)
top_categorias = df_consolidado['categoria'].value_counts().head(8)
top_categorias.plot(kind='barh', color='orange')
plt.title('Top Categorías')
plt.xlabel('Cantidad')

# Gráfico 5: Precio por categoría (boxplot simulado)
plt.subplot(2, 3, 5)
categorias_precio = df_consolidado.groupby('categoria')['precio'].mean().sort_values(ascending=False)[:6]
categorias_precio.plot(kind='bar', color='green')
plt.title('Precio Promedio por Categoría')
plt.ylabel('Precio ($)')
plt.xticks(rotation=45)

# Gráfico 6: Comparativo por fuente
plt.subplot(2, 3, 6)
comparativo = df_consolidado.groupby('origen').agg({
    'precio': 'mean',
    'id': 'count'
}).rename(columns={'id': 'cantidad'})

x_pos = range(len(comparativo))
plt.bar(x_pos, comparativo['cantidad'], color='lightblue', alpha=0.7, label='Cantidad')
plt.ylabel('Cantidad de Registros')
plt.xlabel('Fuente de Datos')
plt.title('Resumen por Fuente')
plt.xticks(x_pos, comparativo.index, rotation=45)
plt.legend()

plt.tight_layout()
plt.savefig('dashboard_etl_integrador.png', dpi=300, bbox_inches='tight')
plt.show()

# ============================================================================
# 💾 EXPORTAR RESULTADOS
# ============================================================================
print(f"\n💾 Exportando resultados finales...")

# Guardar consolidado
df_consolidado.to_csv('datos_consolidados_40_registros.csv', index=False)
print(f"  📁 Datos consolidados: datos_consolidados_40_registros.csv")

# Resumen ejecutivo
resumen = df_consolidado.groupby('origen').agg({
    'precio': ['count', 'mean', 'min', 'max'],
    'categoria': 'nunique'
}).round(2)

resumen.to_csv('resumen_ejecutivo_etl.csv')
print(f"  📊 Resumen ejecutivo: resumen_ejecutivo_etl.csv")

# Mostrar muestra de datos consolidados
print(f"\n📋 MUESTRA DE DATOS CONSOLIDADOS:")
print("=" * 80)
print(df_consolidado.head(15)[['id', 'nombre', 'categoria', 'precio', 'origen']].to_string(index=False))

print(f"\n🎉 ¡PROYECTO ETL INTEGRADOR COMPLETADO!")
print(f"✅ 4 fuentes procesadas")
print(f"✅ {len(df_consolidado)} registros consolidados") 
print(f"✅ Dashboard creado")
print(f"✅ Reportes exportados")
print(f"\n🏆 ¡DOMINIO COMPLETO DE ETL ALCANZADO!")