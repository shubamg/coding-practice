import json
import logging

# Set up logging to display warnings and errors.
logging.basicConfig(level=logging.INFO)


def parse_json_file(filepath):
    """
    Reads JSON data from the given file.
    """
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(f"File not found: {filepath}")
    except json.JSONDecodeError as e:
        logging.error(f"Error parsing JSON: {e}")
    return None


def aggregate_dicts(dicts):
    """
    Aggregates keys from a list of dictionaries.

    For each key found in any dictionary in the list, records:
      - count: number of dictionaries that have that key,
      - total: total number of dictionaries at that level,
      - children: recursively aggregated key info if the value is a dict
        or a list containing dicts.

    Returns a dictionary representing the aggregated key tree.
    """
    aggregated = {}
    total = len(dicts)

    for d in dicts:
        if not isinstance(d, dict):
            continue
        for key, value in d.items():
            if key not in aggregated:
                aggregated[key] = {"count": 0, "children": []}
            aggregated[key]["count"] += 1

            # If the value is a dict, add it for recursive aggregation.
            if isinstance(value, dict):
                aggregated[key]["children"].append(value)
            # If the value is a list, add any dicts in the list.
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        aggregated[key]["children"].append(item)

    # Recursively aggregate children and record the total count.
    for key, info in aggregated.items():
        if info["children"]:
            info["children"] = aggregate_dicts(info["children"])
        else:
            info["children"] = None
        info["total"] = total
    return aggregated


def aggregate_with_top_keys(json_data):
    """
    Aggregates keys from the top-level JSON object, including the top-level keys themselves.

    Special handling:
      - If a top-level key is 'mapping' and its value is a dict, then instead
        of aggregating each individual mapping id, a generic '<mapping_id>' node
        is created whose children are the union of all subtrees of the mapping values.
    """
    if isinstance(json_data, dict):
        aggregated = {}
        for key, value in json_data.items():
            # Special handling for 'mapping'
            if key == "mapping" and isinstance(value, dict):
                mapping_values = list(value.values())
                union_tree = aggregate_dicts(mapping_values)
                aggregated[key] = {
                    "count": 1,
                    "total": 1,
                    "children": {
                        "<mapping_id>": {
                            "count": 1,
                            "total": 1,
                            "children": union_tree
                        }
                    }
                }
            else:
                aggregated[key] = {"count": 1, "total": 1, "children": None}
                if isinstance(value, dict):
                    aggregated[key]["children"] = aggregate_dicts([value])
                elif isinstance(value, list):
                    dict_items = [item for item in value if isinstance(item, dict)]
                    if dict_items:
                        aggregated[key]["children"] = aggregate_dicts(dict_items)
        return aggregated
    elif isinstance(json_data, list):
        return aggregate_dicts(json_data)
    else:
        logging.error("Top-level JSON is not a dictionary or list.")
        return None


def print_key_tree(tree, indent=0):
    """
    Recursively prints the aggregated key tree.
    For each key, prints whether it appears "always" (if count equals total)
    or "sometimes" (if it appears in only some instances).
    """
    indent_str = "  " * indent
    for key, info in tree.items():
        occurrence = "always" if info["count"] == info["total"] else "sometimes"
        print(f"{indent_str}- {key} ({occurrence})")
        if info["children"]:
            print_key_tree(info["children"], indent + 1)


if __name__ == "__main__":
    # Replace 'data.json' with the path to your JSON file.
    filepath = "response.json"
    json_data = parse_json_file(filepath)

    if json_data:
        aggregated_tree = aggregate_with_top_keys(json_data)
        print("Key Tree (including top-level keys and special handling for 'mapping'):")
        print_key_tree(aggregated_tree)
