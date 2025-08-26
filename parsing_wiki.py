import os

import requests
from bs4 import BeautifulSoup


def get_vehicle_name(identifier):
    print(f"Getting vehicle {identifier}")
    url = f'https://wiki.warthunder.com/unit/{identifier}'
    response = requests.get(url)
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.find('div', class_='game-unit_name')
        if title:
            cleaned_name = title.get_text(strip=True)
            #title_text = title.get_text(strip=True)
            #cleaned_name = clean_vehicle_name(title_text)
            print(f"result: {cleaned_name}")
            return cleaned_name
        else:
            print(f"Error with title of {identifier}")
            return None
    else:
        print(f"Failed to get page {url}")
        return "No page"


def get_and_download_image(identifier: str, country: str, vehicle_type: str, image_url: str, img_dir: str):
    try:
        head = requests.head(image_url, timeout=10)

        if head.status_code != 200:
            return "error"

        img = requests.get(image_url, timeout=20)

        if img.status_code == 200:
            country_folder = os.path.join(img_dir, country)
            os.makedirs(country_folder, exist_ok=True)

            type_folder = os.path.join(country_folder, vehicle_type)
            os.makedirs(type_folder, exist_ok=True)

            img_path = os.path.join(type_folder, f"{identifier}.png")

            with open(img_path, "wb") as f:
                f.write(img.content)
            return "ok"

        else:
            return "error"

    except Exception as ex:
        print(f"Failed with {image_url}, {country}, {vehicle_type}: {ex}")
        return "error"
