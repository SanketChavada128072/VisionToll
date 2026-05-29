import cv2
import easyocr
import numpy as np

# Initialize OCR
reader = easyocr.Reader(['en'])

def process_plate(image_bytes):
    # Convert bytes to opencv image
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # OCR Processing
    results = reader.readtext(img)
    
    if results:
        # Get text with highest confidence
        text = results[0][-2].upper().replace(" ", "")
        return text
    return None