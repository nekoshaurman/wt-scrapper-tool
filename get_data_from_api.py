import os
from time import sleep

import requests
import json

import name_normalize
import parsing_wiki

vehicle_subtype_to_type_dict = {
    "aircraft": ["assault", "bomber", "fighter"],
    "tank": ["heavy_tank", "medium_tank", "light_tank", "spaa", "tank_destroyer"],
    "heli": ["utility_helicopter", "attack_helicopter"],
    "ship": ["boat", "heavy_boat", "battlecruiser", "battleship", "light_cruiser",
             "heavy_cruiser", "destroyer", "frigate", "barge"]
}

# Use to get all new datas and images (check main)
FULL_UPDATE = True

# api url
BASE_URL = "https://www.wtvehiclesapi.sgambe.serv00.net/api/vehicles?page={}"

API_DATA = "data from api"  # folder for pages from api
JSON_DATA = "wt/units_data"  # folder for json data for all countries
IMAGES_DATA = "images/units"  # folder to save all images (only air, tanks, helis, no ships)

os.makedirs(API_DATA, exist_ok=True)
os.makedirs(JSON_DATA, exist_ok=True)
os.makedirs(IMAGES_DATA, exist_ok=True)


def save_dict_to_json(file_path: str, data: dict):
    """
    Saves a dictionary as a json file
    :param file_path:
    :param data:
    :return:
    """
    file_path = os.path.join(file_path)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_pages_from_api_json():
    """
    Get all available pages from api with info about vehicles
    :return:
    """
    for page in range(0, 16):
        url = BASE_URL.format(page)
        response = requests.get(url, headers={"accept": "application/json"})
        if response.status_code == 200:
            data = response.json()
            file_path = API_DATA + f"/page_{page}.json"
            save_dict_to_json(file_path, data)
            print(f"saved: {file_path}")
        else:
            print(f"error {page}: {response.status_code}")


def get_subtypes_from_pages_json():
    """
    Summarise all subtypes from pages
    :return:
    """
    subtypes_dict = {}

    for filename in os.listdir(API_DATA):
        file_path = os.path.join(API_DATA, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception as ex:
                print(f"error {filename}: {ex}")
                continue

            for vehicle in data:
                identifier = vehicle.get("identifier")
                vehicle_subtype = vehicle.get("vehicle_type")
                subtypes_dict[identifier] = vehicle_subtype

    types_counter = {}
    for _, vehicle_type in subtypes_dict.items():
        if vehicle_type not in types_counter:
            types_counter[vehicle_type] = 1
        else:
            types_counter[vehicle_type] += 1

    for key in types_counter.keys():
        print(f"{key}: {types_counter[key]}")
        if not vehicle_subtype_to_type_dict.__contains__(key):
            vehicle_subtype_to_type_dict["unknown"] = key


def get_type_from_subtype(subtype: str):
    """
    Return type from subtype of vehicle
    :param subtype:
    :return:
    """
    if subtype in vehicle_subtype_to_type_dict["aircraft"]:
        return "aircraft"
    elif subtype in vehicle_subtype_to_type_dict["tank"]:
        return "tank"
    elif subtype in vehicle_subtype_to_type_dict["heli"]:
        return "heli"
    elif subtype in vehicle_subtype_to_type_dict["ship"]:
        return "ship"
    # elif subtype in vehicle_subtype_to_type_dict["unknown"]:
    #     return "unknown"
    return None


def get_data_from_page_json():
    """
    Parsing json pages and saves info about vehicle to json file.
    Also parsing wt wiki to get image of vehicle
    :return:
    """
    country_dict = {}
    names_dict = {}

    counter = 0

    for filename in os.listdir(API_DATA):
        file_path = os.path.join(API_DATA, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception as ex:
                print(f"error {filename}: {ex}")
                continue

            for vehicle in data:
                counter += 1

                if vehicle.get("vehicle_type") in vehicle_subtype_to_type_dict["ship"]:
                    print(f"Skipped vehicle {vehicle.get('identifier')}, {vehicle.get('vehicle_type')}, {filename}")
                    continue

                identifier = vehicle.get("identifier")

                print(f"{counter}. {identifier}")

                name = parsing_wiki.get_vehicle_name(identifier)
                if name == "No page":
                    print(f"Broken vehicle with identifier {identifier}")
                    print("=====================")
                    continue

                name_without_nomralize = name
                name = name_normalize.clean_unit_name(name)

                vehicle_subtype = vehicle.get("vehicle_type")  # That was subtype, like bomber, fighter etg
                vehicle_type = get_type_from_subtype(vehicle_subtype)  # That was normal type, like tank, ship etg

                country = vehicle.get("country")

                arcade_br = vehicle.get("arcade_br")

                realistic_br = vehicle.get("realistic_br")
                realistic_ground_br = vehicle.get("realistic_ground_br")

                is_premium = vehicle.get("is_premium")
                is_pack = vehicle.get("is_pack")
                on_marketplace = vehicle.get("on_marketplace")
                squadron_vehicle = vehicle.get("squadron_vehicle")

                names_dict[identifier] = name_without_nomralize

                images = vehicle.get("images")
                image_url = images.get("image")

                image_get = None

                for _ in range(3):
                    image_get = parsing_wiki.get_and_download_image(identifier, country, vehicle_type, image_url, IMAGES_DATA)

                    if image_get == "ok":
                        print(f"Image downloaded: {identifier}")
                        print("=====================")
                        break
                    else:
                        print(f"Failed to get image for: {identifier}")
                        sleep(2)

                if image_get != "ok":
                    print(f"Vehicle without image: {identifier}")
                    print("=====================")
                    continue

                if not country_dict.__contains__(country):
                    country_dict[country] = []

                country_dict[country].append({
                    "identifier": identifier,
                    "country": country,
                    "name": name,
                    "vehicle_type": vehicle_type,
                    "vehicle_subtype": vehicle_subtype,
                    "arcade_br": arcade_br,
                    "realistic_br": realistic_br,
                    "realistic_ground_br": realistic_ground_br,
                    "is_premium": is_premium,
                    "is_pack": is_pack,
                    "on_marketplace": on_marketplace,
                    "squadron_vehicle": squadron_vehicle,
                })

    save_dict_to_json("names.json", names_dict)

    for country in country_dict.keys():
        save_dict_to_json(JSON_DATA + f"/{country}.json", country_dict[country])
        # for vehicles in country_dict[country]:
        #     print(vehicles)
        #     save_dict_to_json(JSON_DATA + f"/{country}.json", vehicles)


def is_tech_exists(identifier: str) -> bool:
    """
    Check if vehicle with identifier exists in countries jsons
    :param identifier:
    :return:
    """
    for filename in os.listdir(JSON_DATA):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(JSON_DATA, filename)
        with open(path, "r", encoding="utf-8") as f:
            try:
                arr = json.load(f)
            except Exception:
                continue
        if any(item.get("identifier") == identifier for item in arr):
            return True
    return False


def is_image_exists(identifier: str, country: str, vehicle_type: str) -> bool:
    """
    Check if image of vehicle is already saved
    :param identifier:
    :param country:
    :param vehicle_type:
    :return:
    """
    img_path = os.path.join(IMAGES_DATA, country, vehicle_type, f"{identifier}.png")
    return os.path.exists(img_path)


def update_data_from_page_json():
    """
    Update data about vehicles that doesn't exist in json or download missed image of vehicle
    Analog of get_data_from_page_json
    :return:
    """
    names_path = "names.json"

    counter = 0

    try:
        with open(names_path, "r", encoding="utf-8") as f:
            names_dict = json.load(f)
    except Exception:
        names_dict = {}

    for filename in os.listdir(API_DATA):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(API_DATA, filename)
        with open(path, "r", encoding="utf-8") as f:
            try:
                page_data = json.load(f)
            except Exception:
                continue

        for vehicle in page_data:
            counter += 1
            identifier = vehicle.get("identifier")

            print(f"{counter}. {identifier}")

            if not identifier:
                continue
            if vehicle.get("vehicle_type") in vehicle_subtype_to_type_dict["ship"]:
                continue

            # --- Уже существующая техника ---
            if is_tech_exists(identifier):
                vehicle_type = get_type_from_subtype(vehicle.get("vehicle_type")) or "unknown"
                country = vehicle.get("country")
                image_url = (vehicle.get("images") or {}).get("image")
                if country and image_url and not is_image_exists(identifier, country, vehicle_type):
                    res = parsing_wiki.get_and_download_image(identifier, country, vehicle_type, image_url, IMAGES_DATA)
                    if res == "ok":
                        print(f"Downloaded missing image for {identifier}")
                continue

            # --- Новая техника ---
            name = parsing_wiki.get_vehicle_name(identifier)
            if name == "No page" or not name:
                print(f"Broken vehicle with identifier {identifier}")
                print("=====================")
                continue

            name_without_nomralize = name
            name = name_normalize.clean_unit_name(name)

            country = vehicle.get("country")
            vehicle_type = get_type_from_subtype(vehicle.get("vehicle_type"))
            if not country or not vehicle_type:
                continue

            image_url = (vehicle.get("images") or {}).get("image")
            if not image_url or parsing_wiki.get_and_download_image(identifier, country, vehicle_type, image_url, IMAGES_DATA) != "ok":
                print(f"Vehicle without image (skipped): {identifier}")
                print("=====================")
                continue

            new_item = {
                "identifier": identifier,
                "country": country,
                "name": name,
                "vehicle_type": vehicle_type,
                "vehicle_subtype": vehicle.get("vehicle_type"),
                "arcade_br": vehicle.get("arcade_br"),
                "realistic_br": vehicle.get("realistic_br"),
                "realistic_ground_br": vehicle.get("realistic_ground_br"),
                "is_premium": vehicle.get("is_premium"),
                "is_pack": vehicle.get("is_pack"),
                "on_marketplace": vehicle.get("on_marketplace"),
                "squadron_vehicle": vehicle.get("squadron_vehicle"),
            }

            country_file = os.path.join(JSON_DATA, f"{country}.json")
            if os.path.exists(country_file):
                with open(country_file, "r", encoding="utf-8") as f:
                    arr = json.load(f)
            else:
                arr = []
            arr.append(new_item)
            save_dict_to_json(country_file, arr)

            names_dict.setdefault(identifier, name_without_nomralize)

            print(f"New vehicle: {name}")
            print("=====================")

    save_dict_to_json(names_path, names_dict)
    print("Update complete: only new vehicles added, existing untouched.")


if __name__ == "__main__":
    get_pages_from_api_json()

    # names.json is dictionary of all added vehicles and uses to find bad symbols

    if FULL_UPDATE:
        # Update all files with new info
        get_data_from_page_json()
    else:
        # Get new info from api
        # Checks is there exists vehicle and image of vehicle with identifier
        # If identifier exist - info about vehicle won't update
        update_data_from_page_json()

    # List of all available vehicle_sub_types
    get_subtypes_from_pages_json()
