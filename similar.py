from skimage.metrics import structural_similarity as ssim
import cv2

def calculate_ssim(imageA_path, imageB_path):
    imageA = cv2.imread(imageA_path)
    imageB = cv2.imread(imageB_path)

    grayA = cv2.cvtColor(imageA, cv2.COLOR_BGR2GRAY)
    grayB = cv2.cvtColor(imageB, cv2.COLOR_BGR2GRAY)

    score, diff = ssim(grayA, grayB, full=True)
    print(f"SSIM Score: {score}")
    
    return score


img1 = "men.jpg"
img2 = "women.jpg"

similar = calculate_ssim(img1, img2)
print(f"Score: {similar}")
