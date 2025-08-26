import os
import json
from collections import Counter

JSON_DATA = "wt/units_data"
BACKUP_DATA = "wt/backup_data"
NAMES_JSON_FILE = "names.json"  # dictionary of identifier: name

RUN_DIR_SCAN = True  # check folder JSON_DATA
RUN_SINGLE_FILE_SCAN = True  # check file NAMES_JSON_FILE
APPLY_CHANGES = True
CREATE_BACKUP = True

# Symbols that allowed
_LEADING_TRIM = " \t.-–—·"


def is_letter_or_digit(ch: str) -> bool:
    return ch.isalnum()


def remove_leading_markers(name: str):
    """
    Checks is there special symbol before name and delete it
    """
    if not isinstance(name, str) or not name:
        return name, []

    i = 0
    while i < len(name) and name[i] in _LEADING_TRIM:
        i += 1

    j = i
    removed = []
    while j < len(name) and not is_letter_or_digit(name[j]):
        removed.append(name[j])
        j += 1

    if j > i:
        cleaned = name[:i] + name[j:]
        return cleaned, removed

    return name, []


def _write_backup(path: str, original_text: str):
    if not CREATE_BACKUP:
        return
    bak = path + ".bak"
    try:
        with open(bak, "w", encoding="utf-8") as bf:
            bf.write(original_text)
    except Exception:
        pass


def scan_and_fix_dir(json_dir: str, counts: Counter):
    if not os.path.isdir(json_dir):
        return
    for filename in os.listdir(json_dir):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(json_dir, filename)

        try:
            with open(path, "r", encoding="utf-8") as f:
                original_text = f.read()
            data = json.loads(original_text)
        except Exception:
            continue

        print(f"Open: {path}")

        modified = False

        if isinstance(data, list):
            for item in data:
                if not (isinstance(item, dict) and isinstance(item.get("name"), str)):
                    continue
                old_name = item["name"]
                new_name, removed = remove_leading_markers(old_name)
                if removed:
                    for ch in removed:
                        counts[ch] += 1
                    if APPLY_CHANGES and new_name != old_name:
                        item["name"] = new_name
                        modified = True
                        ident = item.get("identifier")
                        if ident:
                            print(f'  {ident}: "{old_name}" -> "{new_name}"')
                        else:
                            print(f'  name: "{old_name}" -> "{new_name}"')

        elif isinstance(data, dict) and isinstance(data.get("name"), str):
            old_name = data["name"]
            new_name, removed = remove_leading_markers(old_name)
            if removed:
                for ch in removed:
                    counts[ch] += 1
                if APPLY_CHANGES and new_name != old_name:
                    data["name"] = new_name
                    modified = True
                    ident = data.get("identifier")
                    if ident:
                        print(f'  {ident}: "{old_name}" -> "{new_name}"')
                    else:
                        print(f'  name: "{old_name}" -> "{new_name}"')

        if APPLY_CHANGES and modified:
            _write_backup(path, original_text)
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(original_text)
                except Exception:
                    pass


def scan_and_fix_names_file(names_json_path: str, counts: Counter):
    if not os.path.isfile(names_json_path):
        return
    try:
        with open(names_json_path, "r", encoding="utf-8") as f:
            original_text = f.read()
        mapping = json.loads(original_text)
    except Exception:
        return

    print(f"Open: {names_json_path}")

    if not isinstance(mapping, dict):
        return

    modified = False
    for key, val in list(mapping.items()):
        if not isinstance(val, str):
            continue
        old_name = val
        new_name, removed = remove_leading_markers(old_name)
        if removed:
            for ch in removed:
                counts[ch] += 1
            if APPLY_CHANGES and new_name != old_name:
                mapping[key] = new_name
                modified = True
                print(f'  {key}: "{old_name}" -> "{new_name}"')

    if APPLY_CHANGES and modified:
        _write_backup(names_json_path, original_text)
        try:
            with open(names_json_path, "w", encoding="utf-8") as f:
                json.dump(mapping, f, ensure_ascii=False, indent=2)
        except Exception:
            try:
                with open(names_json_path, "w", encoding="utf-8") as f:
                    f.write(original_text)
            except Exception:
                pass


def main():
    counts = Counter()

    if RUN_DIR_SCAN:
        scan_and_fix_dir(JSON_DATA, counts)
    if RUN_SINGLE_FILE_SCAN:
        scan_and_fix_names_file(NAMES_JSON_FILE, counts)

    for ch, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], ord(kv[0]))):
        print(f"{ch} {cnt}")
    if counts:
        print("".join(ch for ch, _ in sorted(counts.items(), key=lambda kv: (-kv[1], ord(kv[0])))))


if __name__ == "__main__":
    main()
