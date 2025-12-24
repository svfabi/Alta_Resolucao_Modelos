# SR4RS Explorer (v01)

**Super-Resolution for Remote Sensing Explorer** é uma ferramenta em Python desenvolvida para visualizar imagens de satélite Sentinel-2 e aplicar técnicas simuladas de Super-Resolução (melhoria de imagem) em áreas de interesse específicas.

## 🚀 Funcionalidades

*   **Busca Automática**: Conecta-se ao Google Earth Engine para encontrar a imagem Sentinel-2 mais recente e com menos nuvens para uma coordenada definida (padrão: Brasília).
*   **Visualização Flexível**:
    *   **Geemap**: Visualização interativa padrão do Earth Engine.
    *   **Folium**: Alternativa leve com suporte a camadas de satélite Google e CartoDB (Claro/Escuro).
*   **Super-Resolução (Simulação)**: Baixa a imagem da área de estudo e aplica algoritmos de melhoria localmente:
    1.  **Bicubic Interpolation**: Upscaling padrão (2x).
    2.  **Unsharp Masking**: Realce de bordas e nitidez.
    3.  **Contrast Enhancement**: Melhoria de histograma/contraste.
    4.  **Deep Learning Mock**: Simulação visual de redes neurais (DSen2/SRGAN) usando filtros avançados.
*   **Interface Moderna**:
    *   Painel de controle flutuante estilo "Glassmorphism" (translúcido).
    *   Suporte a arraste (drag-and-drop) do painel.
    *   Responsivo para dispositivos móveis.
    *   Indicadores de status animados.

## 🛠️ Tecnologias Utilizadas

*   **Python 3.x**
*   **Google Earth Engine API** (Processamento de dados geoespaciais)
*   **Geemap & Folium** (Renderização de mapas interativos)
*   **Pillow (PIL)** (Processamento de imagem local)
*   **HTML5/CSS3/JS** (Interface gráfica injetada)

## 📦 Instalação e Uso

1.  **Configurar Ambiente**:
    Execute o arquivo `setup_env.bat` para criar o ambiente virtual e instalar as dependências listadas em `requirements.txt`.

2.  **Executar**:
    Clique duas vezes em `run.bat` ou execute via terminal:
    ```bash
    python visualize_sr4rs.py
    ```

3.  **Interação**:
    *   Escolha o motor de visualização (Recomendado: 2 - Folium).
    *   Escolha o método de melhoria de imagem.
    *   O mapa abrirá automaticamente no seu navegador padrão.

## 📂 Estrutura de Arquivos

*   `visualize_sr4rs.py`: Script principal.
*   `visualize_sr4rs_v01.py`: Versão congelada (v01) do script.
*   `requirements.txt`: Lista de bibliotecas Python.
*   `setup_env.bat`: Script de instalação automática.
*   `run.bat`: Atalho para execução.

---
*Projeto desenvolvido para exploração de técnicas de Super-Resolução em Sensoriamento Remoto.*