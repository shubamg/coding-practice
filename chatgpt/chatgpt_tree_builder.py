import json
import logging
import re
import tkinter as tk
from tkinter import ttk, messagebox


# ------------------------------
# JSON Processing Code
# ------------------------------

def parse_json_file(filepath):
    """Reads JSON data from the given file."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Error reading JSON: {e}")
    return None


def build_mapping_tree(mapping_data):
    """
    Build a tree from the 'mapping' data.
    Each key in mapping_data is an id. Each value should have a "message" key,
    plus 'parent' and 'children' fields.

    Returns a tuple (roots, nodes) where:
      - roots: list of root nodes (hierarchical structure)
      - nodes: dict mapping node id to node
    Each node is a dict with:
      - "id": node id,
      - "meta": dict with keys such as "author", "create_time", "content", "parent", "children_ids"
      - "children": list (populated by linking nodes)
    """
    nodes = {}
    for node_id, node_value in mapping_data.items():
        message = node_value.get("message") or {}
        meta = {
            "author": message.get("author"),
            "create_time": message.get("create_time"),
            "content": message.get("content"),
            "parent": node_value.get("parent"),
            "children_ids": node_value.get("children", [])
        }
        nodes[node_id] = {"id": node_id, "meta": meta, "children": []}

    roots = []
    for node_id, node in nodes.items():
        parent_id = node["meta"].get("parent")
        if parent_id and parent_id in nodes:
            nodes[parent_id]["children"].append(node)
        else:
            roots.append(node)
    return roots, nodes


# ------------------------------
# Common Logic: Compute Path Choices Data
# ------------------------------

def compute_path_choices_data(node_id, nodes_dict):
    """
    Given a node id and nodes_dict, compute the "path choices" data from that node up to the root.
    For every parent-child pair along the path, if the parent has >1 child and at least one child's
    meta.author.role == 'user', sort the parent's children by create_time and assign a label <m/n>
    (with 1-based indexing). Returns a list of dictionaries with keys:
      'parent_id', 'parent_meta', and 'children' (list of dicts with 'child_id', 'child_meta', 'label', 'chosen').
    """
    current = nodes_dict.get(node_id)
    if not current:
        return []
    path = []
    while current:
        path.append(current)
        parent_id = current["meta"].get("parent")
        if parent_id and parent_id in nodes_dict:
            current = nodes_dict[parent_id]
        else:
            current = None
    path = list(reversed(path))

    choices_data = []
    for i in range(len(path) - 1):
        parent = path[i]
        chosen_child = path[i + 1]
        children = parent["children"]
        if len(children) > 1:
            sorted_children = sorted(children, key=lambda n: n["meta"].get("create_time", 0))
            if not any(child["meta"].get("author", {}).get("role") == "user" for child in sorted_children):
                continue
            total = len(sorted_children)
            children_data = []
            for idx, child in enumerate(sorted_children):
                label = f"<{idx + 1}/{total}>"
                chosen_flag = (child["id"] == chosen_child["id"])
                children_data.append({
                    "child_id": child["id"],
                    "child_meta": child["meta"],
                    "label": label,
                    "chosen": chosen_flag
                })
            choices_data.append({
                "parent_id": parent["id"],
                "parent_meta": parent["meta"],
                "children": children_data
            })
    return choices_data


def compute_full_path_choices_data(node_id, nodes_dict):
    """
    Compute the full path from root to the given node.
    For each level along the path:
      - If a parent has only one child, include a trivial entry with label "<1/1>".
      - If a parent has multiple children, sort them and assign labels (e.g., "<1/3>"),
        marking the chosen child.
    Returns a list of dictionaries representing each level.
    """
    current = nodes_dict.get(node_id)
    if not current:
        return []
    path = []
    while current:
        path.append(current)
        parent_id = current["meta"].get("parent")
        if parent_id and parent_id in nodes_dict:
            current = nodes_dict[parent_id]
        else:
            current = None
    path = list(reversed(path))

    full_path_data = []
    for i in range(len(path) - 1):
        parent = path[i]
        chosen_child = path[i + 1]
        children = parent["children"]
        if len(children) <= 1:
            level_data = {
                "parent_id": parent["id"],
                "parent_meta": parent["meta"],
                "children": [{
                    "child_id": children[0]["id"] if children else "",
                    "child_meta": children[0]["meta"] if children else {},
                    "label": "<1/1>",
                    "chosen": True
                }]
            }
        else:
            sorted_children = sorted(children, key=lambda n: n["meta"].get("create_time", 0))
            total = len(sorted_children)
            children_data = []
            for idx, child in enumerate(sorted_children):
                label = f"<{idx + 1}/{total}>"
                chosen_flag = (child["id"] == chosen_child["id"])
                children_data.append({
                    "child_id": child["id"],
                    "child_meta": child["meta"],
                    "label": label,
                    "chosen": chosen_flag
                })
            level_data = {
                "parent_id": parent["id"],
                "parent_meta": parent["meta"],
                "children": children_data
            }
        full_path_data.append(level_data)
    return full_path_data


# ------------------------------
# UI Code for Computed Choices Window with Full Path Display, Navigation, and Up/Down Arrows
# ------------------------------

def create_choices_window(node_id, nodes_dict):
    """
    Opens a new window displaying the full path from root to the given node.
    The window shows the full text (no trimming) for each level.
    Chosen nodes (when there are alternatives) are highlighted in yellow.
    Up and down arrow buttons allow navigation between highlighted (chosen) nodes.
    A read-only Text widget below the tree shows the selected item's full text.
    """
    # Compute full path data
    full_path_data = compute_full_path_choices_data(node_id, nodes_dict)
    if not full_path_data:
        messagebox.showinfo("No Data", f"Could not compute full path for node {node_id}")
        return

    win = tk.Toplevel()
    win.title("Full Path Choices")

    frame = ttk.Frame(win)
    frame.pack(fill=tk.BOTH, expand=True)

    # Search bar
    search_frame = ttk.Frame(frame)
    search_frame.pack(fill=tk.X, padx=5, pady=5)
    ttk.Label(search_frame, text="Regex Search (id/content):").pack(side=tk.LEFT)
    search_entry = ttk.Entry(search_frame)
    search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

    # Navigation frame for up/down arrows
    nav_frame = ttk.Frame(frame)
    nav_frame.pack(fill=tk.X, padx=5, pady=5)
    up_btn = ttk.Button(nav_frame, text="↑", width=3)
    up_btn.pack(side=tk.LEFT, padx=5)
    down_btn = ttk.Button(nav_frame, text="↓", width=3)
    down_btn.pack(side=tk.LEFT, padx=5)

    # Tree with scrollbars
    tree_frame = ttk.Frame(frame)
    tree_frame.pack(fill=tk.BOTH, expand=True)
    v_scroll = ttk.Scrollbar(tree_frame, orient="vertical")
    v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    h_scroll = ttk.Scrollbar(tree_frame, orient="horizontal")
    h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
    tree = ttk.Treeview(tree_frame, yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    tree.pack(fill=tk.BOTH, expand=True)
    v_scroll.config(command=tree.yview)
    h_scroll.config(command=tree.xview)
    tree["columns"] = ()
    tree.heading("#0", text="Full Path (from root)", anchor="w")
    tree.column("#0", width=1200, minwidth=1200, stretch=False)

    # Tag for chosen nodes (only if alternatives exist) – set foreground to yellow.
    tree.tag_configure("chosen", foreground="yellow")

    # Read-only Text widget for full text selection
    text_frame = ttk.Frame(frame)
    text_frame.pack(fill=tk.X, padx=5, pady=5)
    text_widget = tk.Text(text_frame, height=3, wrap="none")
    text_widget.pack(fill=tk.X, expand=True)
    text_widget.config(state="disabled")

    def populate_tree(data):
        for item in tree.get_children():
            tree.delete(item)
        for level in data:
            parent_meta = level["parent_meta"]
            parent_text = f"Parent: {level['parent_id']} | {parent_meta.get('content', '')}"
            parent_item = tree.insert("", "end", text=parent_text, open=True)
            meta_parent = tree.insert(parent_item, "end", text="Meta Data", open=False)
            for key, val in parent_meta.items():
                tree.insert(meta_parent, "end", text=f"{key}: {val}")
            for child in level["children"]:
                child_text = f"{child['label']} Child: {child['child_id']} | {child['child_meta'].get('content', '')}"
                # Only if there are alternatives (more than one child), highlight the chosen one.
                if len(level["children"]) > 1 and child["chosen"]:
                    tags = ("chosen",)
                    child_text += " (chosen)"
                else:
                    tags = ()
                tree.insert(parent_item, "end", text=child_text, open=True, tags=tags)

    populate_tree(full_path_data)

    def get_all_chosen_items():
        """Return a list of all item IDs in the tree that have the 'chosen' tag."""
        chosen_items = []

        def recurse(item):
            if "chosen" in tree.item(item, "tags"):
                chosen_items.append(item)
            for child in tree.get_children(item):
                recurse(child)

        for item in tree.get_children():
            recurse(item)
        return chosen_items

    def navigate_chosen(direction):
        """
        Navigate to the previous (direction=='up') or next (direction=='down') chosen item.
        If none is currently selected, select the first one.
        """
        chosen_items = get_all_chosen_items()
        if not chosen_items:
            messagebox.showinfo("Navigation", "No highlighted (chosen) nodes available.")
            return
        current = tree.selection()
        if current:
            try:
                idx = chosen_items.index(current[0])
            except ValueError:
                idx = 0
        else:
            idx = 0
        if direction == 'up':
            new_idx = (idx - 1) % len(chosen_items)
        elif direction == 'down':
            new_idx = (idx + 1) % len(chosen_items)
        else:
            return
        new_item = chosen_items[new_idx]
        tree.selection_set(new_item)
        tree.see(new_item)
        # Update text widget
        full_text = tree.item(new_item, "text")
        text_widget.config(state="normal")
        text_widget.delete("1.0", tk.END)
        text_widget.insert(tk.END, full_text)
        text_widget.config(state="disabled")

    up_btn.config(command=lambda: navigate_chosen('up'))
    down_btn.config(command=lambda: navigate_chosen('down'))

    def on_tree_select(event):
        selected = tree.selection()
        if selected:
            full_text = tree.item(selected[0], "text")
            text_widget.config(state="normal")
            text_widget.delete("1.0", tk.END)
            text_widget.insert(tk.END, full_text)
            text_widget.config(state="disabled")

    tree.bind("<<TreeviewSelect>>", on_tree_select)

    def on_search(event):
        regex = search_entry.get()
        try:
            pattern = re.compile(regex, re.IGNORECASE)
        except re.error:
            return
        for it in tree.get_children():
            process_item(it, pattern)

    def process_item(item, pattern):
        text = tree.item(item, "text")
        match = pattern.search(text) if text else None
        children = tree.get_children(item)
        child_match = any(process_item(child, pattern) for child in children)
        if match or child_match:
            tree.item(item, open=True)
            return True
        else:
            tree.item(item, open=False)
            return False

    search_entry.bind("<KeyRelease>", on_search)
    win.mainloop()


# ------------------------------
# Main UI: Entire Tree UI with Global Reset and Flat Filtering on Regex
# ------------------------------

class EntireTreeUI:
    """
    Displays the entire mapping tree in a Treeview with two columns:
      - Column #0: Node structure (ID and trimmed content)
      - Column "action": a gear symbol (⚙) that opens the full path choices window for that node.
    A global Reset button restores the full hierarchical tree.
    When a regex search is performed, the tree is replaced by a flat list of only matching nodes.
    A read-only Text widget below the tree shows full text for selection.
    """

    def __init__(self, root, tree_data, nodes_dict):
        self.root = root
        self.root.title("Entire Mapping Tree")
        self.nodes_dict = nodes_dict
        self.full_data = tree_data  # hierarchical tree (list of root nodes)
        self.setup_ui()
        self.populate_full_tree(self.full_data)

    def get_node_text(self, node):
        """Return a string with the node's ID and a trimmed snippet of its content."""
        snippet = node["meta"].get("content") or ""
        snippet = snippet if len(snippet) <= 50 else snippet[:50] + "..."
        return f"ID: {node['id']} | {snippet}"

    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Top controls: search & reset
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(top_frame, text="Regex Search (id/content):").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(top_frame)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        reset_btn = ttk.Button(top_frame, text="Reset Tree", command=self.reset_all)
        reset_btn.pack(side=tk.LEFT, padx=5)

        # Tree frame with vertical and horizontal scrollbars
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        self.v_scroll = ttk.Scrollbar(tree_frame, orient="vertical")
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.h_scroll = ttk.Scrollbar(tree_frame, orient="horizontal")
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.tree = ttk.Treeview(
            tree_frame,
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
            columns=("action",),
            selectmode="browse"
        )
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.v_scroll.config(command=self.tree.yview)
        self.h_scroll.config(command=self.tree.xview)

        # Configure columns: Column #0 for node structure, column "action" for gear symbol.
        self.tree.heading("#0", text="Node Structure", anchor="w")
        self.tree.column("#0", stretch=False, minwidth=600, width=600)
        self.tree.heading("action", text="Action", anchor="center")
        self.tree.column("action", anchor="center", width=40, stretch=False)

        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # Read-only Text widget for full text selection
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.X, padx=5, pady=5)
        self.text_widget = tk.Text(text_frame, height=3, wrap="none")
        self.text_widget.pack(fill=tk.X, expand=True)
        self.text_widget.config(state="disabled")

    def populate_full_tree(self, data, parent_item=""):
        """Recursively populate the tree with hierarchical (full) data."""
        for node in data:
            node_text = self.get_node_text(node)
            item_id = self.tree.insert(
                parent_item, "end",
                text=node_text,
                values=("⚙",),  # gear symbol for action
                tags=(node["id"],)
            )
            meta_item = self.tree.insert(item_id, "end", text="Meta Data", open=False)
            for k, v in node["meta"].items():
                self.tree.insert(meta_item, "end", text=f"{k}: {v}")
            if node["children"]:
                self.populate_full_tree(node["children"], parent_item=item_id)

    def populate_flat_list(self, pattern):
        """Populate the tree with a flat list of nodes (all nodes in nodes_dict) that match the regex."""
        self.tree.delete(*self.tree.get_children())
        for node in self.nodes_dict.values():
            node_text = self.get_node_text(node)
            if pattern.search(node_text):
                item_id = self.tree.insert(
                    "", "end",
                    text=node_text,
                    values=("⚙",),
                    tags=(node["id"],)
                )
                meta_item = self.tree.insert(item_id, "end", text="Meta Data", open=False)
                for k, v in node["meta"].items():
                    self.tree.insert(meta_item, "end", text=f"{k}: {v}")

    def on_tree_click(self, event):
        """
        If the user clicks on the Action column (gear symbol), open the full path choices window
        for that node.
        """
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        col = self.tree.identify_column(event.x)
        if col != "#1":  # action column is "#1"
            return
        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return
        node_tags = self.tree.item(row_id, "tags")
        if not node_tags:
            return
        node_id = node_tags[0]
        create_choices_window(node_id, self.nodes_dict)

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            full_text = self.tree.item(selected[0], "text")
            self.text_widget.config(state="normal")
            self.text_widget.delete("1.0", tk.END)
            self.text_widget.insert(tk.END, full_text)
            self.text_widget.config(state="disabled")

    def on_search(self, event):
        search_text = self.search_entry.get().strip()
        if search_text:
            try:
                pattern = re.compile(search_text, re.IGNORECASE)
            except re.error:
                return
            self.populate_flat_list(pattern)
        else:
            self.reset_all()

    def reset_all(self):
        """Reset to the full hierarchical view and clear the search box."""
        self.tree.delete(*self.tree.get_children())
        self.populate_full_tree(self.full_data)
        self.search_entry.delete(0, tk.END)

    def run(self):
        self.root.mainloop()


# ------------------------------
# Main Execution: Integration with JSON Processing
# ------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    filepath = "response.json"  # Replace with your JSON file path
    json_data = parse_json_file(filepath)
    if json_data and "mapping" in json_data:
        mapping_data = json_data["mapping"]
        roots, nodes_dict = build_mapping_tree(mapping_data)
        root_ui = tk.Tk()
        ui = EntireTreeUI(root_ui, roots, nodes_dict)
        ui.run()
    else:
        logging.error("No 'mapping' key found in JSON.")
