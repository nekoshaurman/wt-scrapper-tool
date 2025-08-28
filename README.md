# War Thunder Vehicle Data Scraper

This project is a set of Python scripts designed to **scrape, normalize, and maintain structured data** about vehicles from *War Thunder*. It retrieves vehicle information from a [public API by Sgambe33](https://github.com/Sgambe33/WarThunder-Vehicles-API) and the official War Thunder Wiki, cleans names, downloads images, and stores everything in JSON files.

---

## Features

- **Fetch vehicle data** from a custom War Thunder vehicles API.  
- **Parse vehicle names** from War Thunder Wiki pages.  
- **Download vehicle images** from the Wiki and save them in organized folders.  
- **Normalize vehicle names** by removing unwanted symbols, special prefixes, zero-width spaces, and other irregularities.  
- **Validate and clean JSON data** by scanning for unwanted leading symbols.  
- **Backup support**: before modifying JSON files, backups are automatically created.  
- **Support for multiple countries** – data is organized into separate JSON files per country.  

---

## Project Structure

- `get_data_from_api.py` – Main script to fetch vehicle data from the API and Wiki, save JSON files, and download images.  
- `parsing_wiki.py` – Utilities for fetching vehicle names and images from War Thunder Wiki.  
- `name_normalize.py` – Functions to normalize and clean vehicle names (removing prefixes, markers, unicode spaces, etc.).  
- `check_bad_symbols.py` – Scans JSON data (`wt/units_data` and `names.json`) for invalid leading characters and fixes them, optionally creating backups.  
- `names.json` – Dictionary mapping identifiers to original vehicle names.  
- `wt/units_data/*.json` – Country-specific JSON files containing structured vehicle data (e.g., `ussr.json`).  
- `images/units/` – Folder where vehicle images are saved, structured by country and vehicle type.

---

## Installation

1. Clone the repository and install dependencies:

   ```bash
   git clone <your_repo_url>
   cd <your_repo>
   pip install -r requirements.txt
   ```

   **Dependencies:**
   - `requests`
   - `beautifulsoup4`

2. Ensure the following directories exist (they will be auto-created if missing):
   - `wt/units_data`
   - `images/units`
   - `wt/backup_data`

---

## Usage

### Full Update (recommended for first run)
Fetch all pages from the API, parse names, normalize data, and download images:

```bash
python get_data_from_api.py
```

- By default, `FULL_UPDATE = True` in `get_data_from_api.py` will **refresh all files**.

### Incremental Update
If you only want to add new vehicles and keep existing data untouched, set:

```python
FULL_UPDATE = False
```

in `get_data_from_api.py`, then run:

```bash
python get_data_from_api.py
```

### Clean and Validate Names
Run symbol cleanup on JSON files:

```bash
python check_bad_symbols.py
```

This will:
- Remove unwanted leading/trailing symbols from vehicle names.
- Save cleaned results.
- Create `.bak` backups if modifications were made.

---

## Data Output

- **Vehicle JSON Example (`ussr.json`)**:
  ```json
  {
    "identifier": "su-11",
    "country": "ussr",
    "name": "Su-11",
    "vehicle_type": "aircraft",
    "vehicle_subtype": "fighter",
    "arcade_br": 7.7,
    "realistic_br": 7.3,
    "realistic_ground_br": 7.3,
    "is_premium": true,
    "is_pack": false,
    "on_marketplace": false,
    "squadron_vehicle": false
  }
  ```

- **Images**: Stored under `images/units/<country>/<vehicle_type>/<identifier>.png`.

---

## Notes

- Vehicles without Wiki pages or missing images will be skipped.  
- Ships are currently **excluded** from image downloads and processing.  
- If you encounter broken names, use `check_bad_symbols.py` to fix them.

