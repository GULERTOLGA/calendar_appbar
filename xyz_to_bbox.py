"""
XYZ Tile koordinatlarını Bounding Box'a çeviren Python modülü
Web Mercator (EPSG:3857) projeksiyonu kullanır
"""

import math


def tile_to_bbox(x, y, z):
    """
    XYZ tile koordinatlarını lat/lon bounding box'a çevirir
    
    Args:
        x (int): Tile X koordinatı
        y (int): Tile Y koordinatı
        z (int): Zoom seviyesi
    
    Returns:
        dict: {
            'min_lon': float,
            'min_lat': float,
            'max_lon': float,
            'max_lat': float
        }
    """
    # Tile sayısı
    n = 2.0 ** z
    
    # Batı (min longitude)
    min_lon = x / n * 360.0 - 180.0
    
    # Doğu (max longitude)
    max_lon = (x + 1) / n * 360.0 - 180.0
    
    # Kuzey (max latitude)
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * y / n)))
    max_lat = math.degrees(lat_rad)
    
    # Güney (min latitude)
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * (y + 1) / n)))
    min_lat = math.degrees(lat_rad)
    
    return {
        'min_lon': min_lon,
        'min_lat': min_lat,
        'max_lon': max_lon,
        'max_lat': max_lat
    }


def tile_to_bbox_tuple(x, y, z):
    """
    XYZ tile koordinatlarını bbox tuple'ına çevirir
    
    Args:
        x (int): Tile X koordinatı
        y (int): Tile Y koordinatı
        z (int): Zoom seviyesi
    
    Returns:
        tuple: (min_lon, min_lat, max_lon, max_lat)
    """
    bbox = tile_to_bbox(x, y, z)
    return (bbox['min_lon'], bbox['min_lat'], bbox['max_lon'], bbox['max_lat'])


def tile_to_bbox_wkt(x, y, z):
    """
    XYZ tile koordinatlarını WKT POLYGON formatına çevirir
    
    Args:
        x (int): Tile X koordinatı
        y (int): Tile Y koordinatı
        z (int): Zoom seviyesi
    
    Returns:
        str: WKT POLYGON string
    """
    bbox = tile_to_bbox(x, y, z)
    return (
        f"POLYGON(("
        f"{bbox['min_lon']} {bbox['min_lat']}, "
        f"{bbox['max_lon']} {bbox['min_lat']}, "
        f"{bbox['max_lon']} {bbox['max_lat']}, "
        f"{bbox['min_lon']} {bbox['max_lat']}, "
        f"{bbox['min_lon']} {bbox['min_lat']}"
        f"))"
    )


def tile_center(x, y, z):
    """
    Tile'ın merkez koordinatlarını döndürür
    
    Args:
        x (int): Tile X koordinatı
        y (int): Tile Y koordinatı
        z (int): Zoom seviyesi
    
    Returns:
        dict: {'lon': float, 'lat': float}
    """
    bbox = tile_to_bbox(x, y, z)
    return {
        'lon': (bbox['min_lon'] + bbox['max_lon']) / 2,
        'lat': (bbox['min_lat'] + bbox['max_lat']) / 2
    }


def parse_tile_url(url):
    """
    XYZ tile URL'inden koordinatları parse eder
    
    Args:
        url (str): Tile URL (örn: "https://tile.openstreetmap.org/5/16/10.png")
    
    Returns:
        dict: {'x': int, 'y': int, 'z': int} veya None
    """
    import re
    
    # XYZ pattern: /z/x/y veya /{z}/{x}/{y}
    pattern = r'/(\d+)/(\d+)/(\d+)'
    match = re.search(pattern, url)
    
    if match:
        z, x, y = map(int, match.groups())
        return {'x': x, 'y': y, 'z': z}
    
    return None


# ===== ÖRNEK KULLANIM =====
if __name__ == "__main__":
    print("=" * 60)
    print("XYZ Tile to BBox Converter")
    print("=" * 60)
    
    # Örnek 1: Temel kullanım
    print("\n📍 Örnek 1: İstanbul tile (z=10, x=630, y=368)")
    x, y, z = 630, 368, 10
    bbox = tile_to_bbox(x, y, z)
    print(f"Bounding Box: {bbox}")
    print(f"Tuple format: {tile_to_bbox_tuple(x, y, z)}")
    
    # Örnek 2: Merkez koordinat
    print("\n📍 Örnek 2: Tile merkezi")
    center = tile_center(x, y, z)
    print(f"Center: {center}")
    
    # Örnek 3: WKT format
    print("\n📍 Örnek 3: WKT POLYGON")
    wkt = tile_to_bbox_wkt(x, y, z)
    print(f"WKT: {wkt}")
    
    # Örnek 4: URL'den parse etme
    print("\n📍 Örnek 4: URL'den parse")
    url = "https://tile.openstreetmap.org/10/630/368.png"
    coords = parse_tile_url(url)
    if coords:
        print(f"URL: {url}")
        print(f"Parsed coords: {coords}")
        bbox = tile_to_bbox(coords['x'], coords['y'], coords['z'])
        print(f"BBox: {bbox}")
    
    # Örnek 5: Farklı zoom seviyeleri
    print("\n📍 Örnek 5: Aynı nokta farklı zoom seviyeleri")
    x, y = 5, 3
    for zoom in [3, 5, 8]:
        bbox = tile_to_bbox(x, y, zoom)
        print(f"Zoom {zoom}: {bbox}")
    
    # Örnek 6: İnteraktif mod
    print("\n" + "=" * 60)
    print("İnteraktif Kullanım")
    print("=" * 60)
    try:
        z_input = input("Zoom seviyesi (z): ")
        x_input = input("X koordinatı: ")
        y_input = input("Y koordinatı: ")
        
        z, x, y = int(z_input), int(x_input), int(y_input)
        bbox = tile_to_bbox(x, y, z)
        
        print(f"\n✅ Sonuç:")
        print(f"  Tile: z={z}, x={x}, y={y}")
        print(f"  Min Lon: {bbox['min_lon']:.6f}")
        print(f"  Min Lat: {bbox['min_lat']:.6f}")
        print(f"  Max Lon: {bbox['max_lon']:.6f}")
        print(f"  Max Lat: {bbox['max_lat']:.6f}")
        print(f"  Center: {tile_center(x, y, z)}")
        
    except (ValueError, EOFError, KeyboardInterrupt):
        print("\n👋 Program sonlandırıldı")
