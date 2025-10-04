from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
import time
from PIL import Image, ImageEnhance, ImageFilter
import os
import cv2
import numpy as np


service = Service("msedgedriver.exe")# I'm using edge here, but you can you use chrome
options = Options()
options.add_argument("--force-device-scale-factor=1")  # you can try playing with this for better quality
options.add_argument("--start-maximized")
driver = webdriver.Edge(service=service, options=options)

base_url = "https://univ-scholarvox-com/" # Put the link of your scholarvox book
driver.get(base_url)
input("Log in manually, then press Enter here...") # Input in the browser, then enter in the console

driver.set_window_size(1080, 1920)
driver.minimize_window()

base_dir = "screenshots"
dirs = { # Just a few variants for better quality
    "original": os.path.join(base_dir, "original"),
    "pil": os.path.join(base_dir, "pil_enhanced"),
    "ai": os.path.join(base_dir, "ai_upscaled"),
    "hybrid": os.path.join(base_dir, "hybrid"),
}


for d in dirs.values():
    os.makedirs(d, exist_ok=True)
pdf_paths = {k: [] for k in dirs}
total_pages = 999
scroll_pause_time = 4 # Adjust according to your internet speed
resume_page = 0

sr = cv2.dnn_superres.DnnSuperResImpl_create()
sr.readModel("FSRCNN_x2.pb")  # cpu AI upscaling, you can try heavier models if you have a compatible gpu
sr.setModel("fsrcnn", 2)


for key, folder in dirs.items():
    existing_files = sorted([os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".png")])
    pdf_paths[key].extend(existing_files)

for page_num in range(resume_page, total_pages + 1):
    url = f"{base_url}/{page_num}"
    driver.get(url)
    time.sleep(scroll_pause_time)

    try:
        fit_button = driver.find_element(By.ID, "btn-fit-height") # Centers the image in the middle of the page
        driver.execute_script("arguments[0].click();", fit_button)
        time.sleep(5)
    except Exception as e:
        print(f"Page {page_num}: Fit Height button not found or error: {e}")

    screenshot_path = os.path.join(base_dir, f"full_page_{page_num}.png")
    driver.save_screenshot(screenshot_path)

    img = Image.open(screenshot_path)
    width, height = img.size
    left = (width // 6) * 0.6
    right = width - left
    cropped_img = img.crop((left, 0, right, height)) # just a crop

    orig_path = os.path.join(dirs["original"], f"page_{page_num}.png")
    cropped_img.save(orig_path)
    pdf_paths["original"].append(orig_path)

    pil_img = cropped_img.filter(ImageFilter.SHARPEN)
    enhancer = ImageEnhance.Contrast(pil_img)
    pil_img = enhancer.enhance(1.3)
    pil_path = os.path.join(dirs["pil"], f"page_{page_num}.png")
    pil_img.save(pil_path)
    pdf_paths["pil"].append(pil_path)

    img_cv = cv2.cvtColor(np.array(cropped_img), cv2.COLOR_RGB2BGR)
    upscaled_cv = sr.upsample(img_cv)
    ai_img = Image.fromarray(cv2.cvtColor(upscaled_cv, cv2.COLOR_BGR2RGB))
    ai_path = os.path.join(dirs["ai"], f"page_{page_num}.png")
    ai_img.save(ai_path)
    pdf_paths["ai"].append(ai_path)

    hybrid_img = ai_img.filter(ImageFilter.SHARPEN)
    enhancer = ImageEnhance.Contrast(hybrid_img)
    hybrid_img = enhancer.enhance(1.3)
    hybrid_path = os.path.join(dirs["hybrid"], f"page_{page_num}.png")
    hybrid_img.save(hybrid_path)
    pdf_paths["hybrid"].append(hybrid_path)

    print(f"Processed page {page_num}/{total_pages}")

driver.quit()

for key, paths in pdf_paths.items(): # Merging all pages to the same 
    image_list = [Image.open(p).convert("RGB") for p in sorted(paths)]
    if image_list:
        out_file = f"document_{key}.pdf"
        image_list[0].save(out_file, save_all=True, append_images=image_list[1:])
        print(f"Saved {out_file} with {len(paths)} pages.") 