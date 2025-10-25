from PIL import Image, ImageFilter, ImageOps

def apply_grayscale(image): 
    return image.convert("L")

def apply_sepia(image):
    image = image.convert("RGB")
    sepia_matrix = (
        0.393, 0.769, 0.189, 0,
        0.349, 0.686, 0.168, 0,
        0.272, 0.534, 0.131, 0
    )
    return image.convert("RGB", sepia_matrix)

def apply_posterize(image):
    return ImageOps.posterize(image, 3)

def apply_blur(image):
    return image.filter(ImageFilter.GaussianBlur(radius=3))

def apply_edge(image):
    return image.filter(ImageFilter.FIND_EDGES)

def apply_solarize(image):
    return ImageOps.solarize(image, threshold=80)

def apply_filter(image, filter_name):
    filters = {
        'grayscale': apply_grayscale,
        'sepia': apply_sepia,
        'posterize': apply_posterize,
        'blur': apply_blur,
        'edge': apply_edge,
        'solarize': apply_solarize,
    }

    if filter_name in filters:
        return filters[filter_name](image)
    else:
        raise ValueError(f"Filter '{filter_name}' not recognized.")