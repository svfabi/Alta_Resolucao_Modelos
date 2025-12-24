import ee
import geemap
import webbrowser
import os
import folium
from PIL import Image, ImageFilter, ImageEnhance
import base64
import requests

# Inicializa a API do Earth Engine
try:
    ee.Initialize()
except Exception:
    ee.Authenticate()
    ee.Initialize()

# Prompt para escolha do visualizador
print("\nEscolha o motor de visualização:")
print("1 - Geemap (Padrão)")
print("2 - Folium (Alternativa Leve)")
viz_choice = input("Digite a opção desejada (1 ou 2): ").strip()

# Prompt para escolha do método de Super-Resolução/Melhoria
print("\nEscolha o método de melhoria de imagem (Super-Resolução):")
print("1 - Bicubic Interpolation (Padrão - 2x)")
print("2 - Unsharp Masking (Realce de Bordas/Nitidez)")
print("3 - Contrast Enhancement (Melhoria de Contraste)")
print("4 - Deep Learning Mock (Simulação DSen2/SRGAN)")
sr_choice = input("Digite o código do método (1-4): ").strip()

try:
    # Define um polígono de 1x1 km em Brasília
    # Coordenadas centrais aproximadas (Altere aqui se quiser outro local)
    point = ee.Geometry.Point([-47.8825, -15.7942])
    # Buffer de 500m e bounds para criar o quadrado de 1km
    geometry = point.buffer(500).bounds()
    
    # Busca a imagem Sentinel-2 Original correspondente
    # Filtra pela localização e ordena por cobertura de nuvens
    print("Buscando imagem Sentinel-2 mais recente com poucas nuvens...")
    s2_collection = ee.ImageCollection('COPERNICUS/S2_HARMONIZED') \
        .filterBounds(geometry) \
        .sort('CLOUDY_PIXEL_PERCENTAGE')
        
    s2_image = s2_collection.first()
    s2_vis_params = {'min': 0, 'max': 3000, 'bands': ['B4', 'B3', 'B2']}
    output_file = "sr4rs_visualization.html"

    # --- Processamento de Super Resolução (Simulação/Placeholder SR4RS) ---
    print("Preparando imagem para Super Resolução...")
    work_dir = os.path.dirname(os.path.abspath(__file__))
    img_original_tif = os.path.join(work_dir, "s2_original.tif")
    img_sr_png = os.path.join(work_dir, "s2_super_res.png")

    # 1. Baixa a imagem visualizada (RGB) do Earth Engine
    # Convertemos para uint8 visualizado para garantir compatibilidade
    s2_visualized = s2_image.clip(geometry).visualize(**s2_vis_params)
    
    # Download direto via URL para evitar dependência do 'geedim'
    url = s2_visualized.getDownloadURL({'region': geometry, 'scale': 10, 'crs': 'EPSG:3857', 'format': 'GEO_TIFF'})
    response = requests.get(url)
    with open(img_original_tif, 'wb') as f:
        f.write(response.content)

    # 2. Aplica "Super Resolução" com base na escolha
    method_name = "Processado"
    if os.path.exists(img_original_tif):
        with Image.open(img_original_tif) as img:
            new_size = (img.width * 2, img.height * 2)
            
            if sr_choice == '2':
                print("Aplicando filtro de Nitidez (Unsharp Mask)...")
                # Redimensiona e aplica filtro de realce
                sr_image = img.resize(new_size, Image.BICUBIC)
                sr_image = sr_image.filter(ImageFilter.UnsharpMask(radius=2, percent=150))
                method_name = "Sharpening (Nitidez)"
            elif sr_choice == '3':
                print("Aplicando melhoria de Contraste...")
                sr_image = img.resize(new_size, Image.BICUBIC)
                enhancer = ImageEnhance.Contrast(sr_image)
                sr_image = enhancer.enhance(1.4) # Aumenta contraste em 40%
                method_name = "Contrast Boost"
            elif sr_choice == '4':
                print("Simulando arquitetura Deep Learning (DSen2/SRGAN)...")
                # Simula a textura de GANs usando Lanczos (preserva detalhes) + filtro de detalhe
                sr_image = img.resize(new_size, Image.LANCZOS)
                sr_image = sr_image.filter(ImageFilter.DETAIL)
                method_name = "DL Simulation (DSen2)"
            else:
                print("Aplicando Interpolação Bicúbica...")
                sr_image = img.resize(new_size, Image.BICUBIC)
                method_name = "Bicubic (Padrão)"

            sr_image.save(img_sr_png)
            print(f"Imagem de Super Resolução salva em: {img_sr_png}")

    # Função auxiliar para embutir imagem no HTML (evita erros de CORS local)
    def get_img_b64(path):
        with open(path, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode('utf-8')
    
    sr_b64 = get_img_b64(img_sr_png) if os.path.exists(img_sr_png) else None
    # ---------------------------------------------------------------------

    if viz_choice == '2':
        # --- Modo Folium ---
        print("Gerando mapa com Folium...")
        # Centraliza (Folium usa [Lat, Lon], EE usa [Lon, Lat])
        center = geometry.centroid(1).coordinates().getInfo()[::-1]
        m = folium.Map(location=center, zoom_start=15)
        
        # Adiciona Mapas Base Extras
        folium.TileLayer('cartodbpositron', name='Positron (Claro)').add_to(m)
        folium.TileLayer('cartodbdark_matter', name='Dark Matter (Escuro)').add_to(m)
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            attr='Google',
            name='Google Satellite',
            overlay=False,
            control=True
        ).add_to(m)
        
        # Adiciona ROI (GeoJSON)
        folium.GeoJson(geometry.getInfo(), name='ROI 1x1km', 
                      style_function=lambda x: {'color': 'red', 'fillColor': 'transparent'}).add_to(m)
        
        # Adiciona Camada Sentinel-2 (Tiles EE)
        map_id = s2_image.clip(geometry).getMapId(s2_vis_params)
        folium.raster_layers.TileLayer(
            tiles=map_id['tile_fetcher'].url_format,
            attr='Google Earth Engine',
            name='Sentinel-2 (Original)',
            overlay=True,
            control=True
        ).add_to(m)
        
        # Adiciona a Camada de Super Resolução (Overlay)
        if sr_b64:
            # Calcula bounds para o overlay (Lat/Lon)
            bounds_info = geometry.bounds().getInfo()['coordinates'][0]
            lats = [p[1] for p in bounds_info]
            lons = [p[0] for p in bounds_info]
            overlay_bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]
            
            folium.raster_layers.ImageOverlay(
                image=sr_b64, bounds=overlay_bounds, name=f'SR4RS ({method_name})', opacity=1, zindex=10
            ).add_to(m)

        folium.LayerControl().add_to(m)
        m.save(output_file)
    else:
        # --- Modo Geemap (Padrão) ---
        print("Gerando mapa com Geemap...")
        Map = geemap.Map()
        Map.add_basemap("HYBRID")
        Map.centerObject(geometry, 15)
        Map.addLayer(geometry, {'color': 'red', 'fillColor': '00000000'}, 'ROI 1x1km', False)
        Map.addLayer(s2_image.clip(geometry), s2_vis_params, 'Sentinel-2 (Original)')
        Map.to_html(output_file)

    # --- Início da customização da interface gráfica ---
    # Lê o arquivo HTML gerado para injetar CSS e HTML personalizados
    with open(output_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # Define o HTML/CSS da interface moderna (Glassmorphism, Animações, Responsividade)
    custom_ui = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@300;400;600&display=swap');
        
        .modern-overlay {{
            position: absolute;
            top: 20px;
            right: 60px; /* Ajustado para não cobrir controles padrão do mapa */
            z-index: 9999;
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            padding: 25px;
            border-radius: 20px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 320px;
            transition: box-shadow 0.3s ease;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }}
        
        .modern-overlay:hover {{
            box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.45);
        }}

        .header-container {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 15px;
            border-bottom: 1px solid rgba(0,0,0,0.1);
            padding-bottom: 10px;
            cursor: move;
        }}

        .app-title {{
            font-size: 1.4rem;
            font-weight: 600;
            color: #2c3e50;
            margin: 0;
        }}

        .live-indicator {{
            width: 12px;
            height: 12px;
            background-color: #2ecc71;
            border-radius: 50%;
            box-shadow: 0 0 0 rgba(46, 204, 113, 0.4);
            animation: pulse 2s infinite;
        }}

        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(46, 204, 113, 0.7); }}
            70% {{ box-shadow: 0 0 0 10px rgba(46, 204, 113, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(46, 204, 113, 0); }}
        }}

        .info-text {{
            font-size: 0.95rem;
            color: #555;
            margin-bottom: 20px;
            line-height: 1.6;
        }}

        .btn-modern {{
            display: flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            padding: 12px;
            margin-bottom: 12px;
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            text-decoration: none;
        }}

        .btn-primary {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(118, 75, 162, 0.3);
        }}

        .btn-primary:hover {{
            transform: scale(1.02);
            box-shadow: 0 6px 20px rgba(118, 75, 162, 0.4);
        }}

        .btn-secondary {{
            background: white;
            color: #764ba2;
            border: 2px solid #764ba2;
        }}

        .btn-secondary:hover {{
            background: #f8f9fa;
            transform: scale(1.02);
        }}

        /* Responsividade para dispositivos móveis */
        @media (max-width: 600px) {{
            .modern-overlay {{
                top: auto;
                bottom: 0;
                right: 0;
                left: 0;
                max-width: 100%;
                border-radius: 20px 20px 0 0;
                transform: none !important;
                padding: 20px;
            }}
        }}
    </style>

    <div class="modern-overlay" id="draggable-panel">
        <div class="header-container">
            <h3 class="app-title">SR4RS Explorer</h3>
            <div class="live-indicator" title="Sistema Ativo"></div>
        </div>
        <p class="info-text">
            Visualização Sentinel-2 (1x1km).<br>
            Método: <strong>{method_name}</strong><br>
            Interface moderna com suporte a caracteres especiais (ç, ã) e animações.
        </p>
        <button class="btn-modern btn-primary" onclick="alert('Funcionalidade de Download em breve!')">
            ⬇ Baixar Imagem
        </button>
        <button class="btn-modern btn-secondary" onclick="alert('Exibindo metadados...')">
            ℹ Ver Metadados
        </button>
    </div>

    <script>
        // Torna o painel arrastável
        (function() {{
            var panel = document.getElementById("draggable-panel");
            var header = panel.querySelector(".header-container");
            var isDragging = false;
            var currentX; var currentY;
            var initialX; var initialY;
            var xOffset = 0; var yOffset = 0;

            header.addEventListener("mousedown", dragStart);
            document.addEventListener("mouseup", dragEnd);
            document.addEventListener("mousemove", drag);

            function dragStart(e) {{
                initialX = e.clientX - xOffset;
                initialY = e.clientY - yOffset;
                if (header.contains(e.target)) {{
                    isDragging = true;
                }}
            }}
            function dragEnd(e) {{
                initialX = currentX;
                initialY = currentY;
                isDragging = false;
            }}
            function drag(e) {{
                if (isDragging) {{
                    e.preventDefault();
                    currentX = e.clientX - initialX;
                    currentY = e.clientY - initialY;
                    xOffset = currentX;
                    yOffset = currentY;
                    panel.style.transform = "translate3d(" + currentX + "px, " + currentY + "px, 0)";
                }}
            }}
        }})();
    </script>
    """

    # Injeta o código antes do fechamento do body
    if "</body>" in html_content:
        html_content = html_content.replace("</body>", f"{custom_ui}\n</body>")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
    # --- Fim da customização ---

    print(f"Mapa gerado com sucesso: {os.path.abspath(output_file)}")
    webbrowser.open(os.path.abspath(output_file))

except Exception as e:
    print(f"Ocorreu um erro: {e}")