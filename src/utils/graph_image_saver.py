import os
import io
from PIL import Image as PILImage
from loguru import logger
from services.graphs.teacher_graph import part_1_graph


def save_graph_image(output_path: str = "graph.png", xray: bool = True) -> bool:
    """
    Guarda una imagen del grafo en formato PNG usando Mermaid.
    
    Args:
        output_path (str): Ruta donde guardar la imagen. Por defecto "graph.png"
        xray (bool): Si True, incluye información adicional en el grafo. Por defecto True
        
    Returns:
        bool: True si se guardó exitosamente, False en caso contrario
    """
    try:
        # Obtener los datos de la imagen del grafo en formato Mermaid PNG
        img_data = part_1_graph.get_graph(xray=xray).draw_mermaid_png()
        
        # Crear la imagen desde los datos binarios
        img = PILImage.open(io.BytesIO(img_data))
        
        # Crear el directorio si no existe
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        
        # Guardar la imagen
        img.save(output_path)
        
        logger.info(f"Imagen del grafo guardada exitosamente en: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error al guardar la imagen del grafo: {e}")
        return False


def save_graph_image_with_custom_name(base_name: str = "graph", directory: str = ".", xray: bool = True) -> str:
    """
    Guarda una imagen del grafo con un nombre personalizado y timestamp.
    
    Args:
        base_name (str): Nombre base para el archivo. Por defecto "graph"
        directory (str): Directorio donde guardar. Por defecto directorio actual
        xray (bool): Si True, incluye información adicional en el grafo. Por defecto True
        
    Returns:
        str: Ruta completa del archivo guardado, o None si hubo error
    """
    from datetime import datetime
    
    try:
        # Crear nombre con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{base_name}_{timestamp}.png"
        output_path = os.path.join(directory, filename)
        
        # Usar la función principal para guardar
        if save_graph_image(output_path, xray):
            return output_path
        else:
            return None
            
    except Exception as e:
        logger.error(f"Error al crear nombre personalizado para la imagen: {e}")
        return None
