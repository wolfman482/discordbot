from transformers import pipeline
from PIL import Image

class ImprovedGenderDetector:
    def __init__(self):
        # This model may handle diverse images better
        self.classifier = pipeline(
            "image-classification",
            model="rizvandwiki/gender-classification-2"
        )
    
    def detect_gender(self, image_path):
        try:
            result = self.classifier(image_path)
            gender = result[0]['label']
            confidence = result[0]['score'] * 100
            
            # Normalize output
            if 'female' in gender.lower() or 'woman' in gender.lower():
                gender = 'Woman'
            else:
                gender = 'Man'
            
            return gender, confidence
        except Exception as e:
            print(f"Error: {e}")
            return None, 0

# Test
detector = ImprovedGenderDetector()
gender, conf = detector.detect_gender('men.jpg')
print(f"Result: {gender} ({conf:.1f}%)")