import json
import os
import networkx as nx
import matplotlib.pyplot as plt

# --- Global Constants ---
MITIGATION_DIR = "mitigation_texts"
STRESSORS_FILE = "stressors.json"

# --- Helper Functions ---
def ask_yes_no(prompt):
    """Asks a yes/no question and returns a boolean."""
    while True:
        response = input(prompt).strip().lower()
        if response in ['yes', 'y']:
            return True
        elif response in ['no', 'n']:
            return False
        else:
            print("Please enter yes or no.")

# --- Class Definitions ---
class StressorConfig:
    """Loads and provides access to the stressor data from the JSON file."""
    def __init__(self, stressors_file_path):
        with open(stressors_file_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f) # self.data is the dict {node: [connected_nodes]}

    def get_assessable_items(self):
        """
        Returns a list of all main keys from the JSON data.
        Note: This method is not directly used by the current hierarchical
        assessment in PoEAnalysis but can be useful for other purposes.
        """
        return list(self.data.keys())

class MitigationLibrary:
    """Loads and provides mitigation texts."""
    def __init__(self, mitigation_dir_path):
        self.mitigation_texts = {}
        if not os.path.exists(mitigation_dir_path):
            print(f"Warning: Mitigation directory '{mitigation_dir_path}' not found. No mitigations will be loaded.")
            return
        if not os.path.isdir(mitigation_dir_path):
            print(f"Warning: '{mitigation_dir_path}' is not a directory. No mitigations will be loaded.")
            return

        for fname in os.listdir(mitigation_dir_path):
            if fname.endswith('.txt'):
                key = fname[:-4] # Key is filename without .txt
                try:
                    with open(os.path.join(mitigation_dir_path, fname), 'r', encoding='utf-8') as f:
                        self.mitigation_texts[key] = f.read()
                except Exception as e:
                    print(f"Error reading mitigation file {fname}: {e}")

    def get_text(self, item_key):
        """Gets mitigation text for a given item key.
        Ensure mitigation filenames match the keys (e.g., primary activity names),
        handling special characters like '/' by replacing them with '_' in filenames.
        """
        # Example sanitization for keys that might contain characters not ideal for filenames:
        sanitized_key = item_key.replace('/', '_').replace('\\', '_') # Basic sanitization
        
        # Try sanitized key first, then original key if no direct sanitization rule applied for all cases
        text = self.mitigation_texts.get(sanitized_key)
        if text is None:
            text = self.mitigation_texts.get(item_key)

        return text if text is not None else f"No mitigation information available for '{item_key}' (tried key: '{sanitized_key}')."


class PoEGraph:
    """Builds and manages the Pathways of Effects graph."""
    def __init__(self, stressor_data_dict):
        self.G = nx.DiGraph()
        self.stressor_data = stressor_data_dict
        self.build_graph()

    def build_graph(self):
        """Builds the graph from the stressor data."""
        all_nodes = set()
        for parent_node, child_nodes_list in self.stressor_data.items():
            all_nodes.add(parent_node)
            for child_node in child_nodes_list:
                all_nodes.add(child_node)

        for node in all_nodes:
            self.G.add_node(node)

        for parent_node, child_nodes_list in self.stressor_data.items():
            for child_node in child_nodes_list:
                self.G.add_edge(parent_node, child_node)

    def get_paths(self, active_stressors):
        """Identifies all paths from active stressors to terminal nodes in the graph."""
        paths = []
        terminal_nodes = [node for node in self.G.nodes() if self.G.out_degree(node) == 0]

        for stressor in active_stressors:
            if stressor not in self.G:
                print(f"Warning: Active stressor '{stressor}' not found in the graph.")
                continue
            for terminal_node in terminal_nodes:
                if terminal_node not in self.G:
                    continue
                
                if stressor == terminal_node:
                    if self.G.out_degree(stressor) == 0:
                         paths.append([stressor])
                    continue

                try:
                    for path in nx.all_simple_paths(self.G, source=stressor, target=terminal_node):
                        paths.append(path)
                except nx.NetworkXNoPath:
                    continue
                except nx.NodeNotFound:
                    print(f"Warning: Node not found during path search (source: '{stressor}', target: '{terminal_node}').")
                    continue
        return paths

    def visualize(self, active_stressors):
        """Visualizes the graph, highlighting active stressors and pathways."""
        if not self.G.nodes():
            print("Graph is empty, nothing to visualize.")
            return
            
        plt.figure(figsize=(15, 12)) # Adjusted figure size
        try:
            pos = nx.kamada_kawai_layout(self.G)
        except Exception: # Broader exception for layout failures
            print("Kamada-Kawai layout failed, attempting spring layout.")
            try:
                pos = nx.spring_layout(self.G, k=0.7, iterations=70, seed=42) # Adjusted spring layout params
            except Exception as e:
                print(f"Spring layout also failed: {e}. Using circular layout as a last resort.")
                pos = nx.circular_layout(self.G)


        node_colors = []
        node_sizes = []
        for node in self.G.nodes():
            if node in active_stressors:
                node_colors.append('red')
                node_sizes.append(2500)
            elif self.G.out_degree(node) == 0:
                node_colors.append('skyblue') # Changed from lightblue for better contrast
                node_sizes.append(1800)
            else:
                node_colors.append('lightgrey')
                node_sizes.append(1500)
        
        edge_alpha = 0.6
        # Highlight edges in paths if paths are provided and few enough to be clear
        # This part can be complex if there are too many paths / active stressors
        # For now, keeping edges uniform.

        nx.draw_networkx_nodes(self.G, pos, node_color=node_colors, node_size=node_sizes, alpha=0.9)
        nx.draw_networkx_edges(self.G, pos, arrowstyle='->', arrowsize=15, edge_color='gray', alpha=edge_alpha, width=1.2)
        nx.draw_networkx_labels(self.G, pos, font_size=8, font_weight='bold')

        plt.title("Pathways of Effects", fontsize=16)
        plt.axis('off')
        plt.tight_layout()
        plt.show()

class PoEAnalysis:
    """Manages the overall analysis process."""
    PRIMARY_ACTIVITIES = [
        "Use of Machinery on Land / Alteration of Riparian Vegetation",
        "Use of Machinery in Water",
        "Placement of Materials in Water",
        "Removal of Materials (including aquatic vegetation) from Water",
        "Water Level / Flow Modification",
        "Water Diversion",
        "Dewatering",
        "Detonation in or Near Water",
        "Introduction of Underwater Noise"
    ]

    def __init__(self, stressor_config, mitigation_lib, poe_graph):
        self.stressor_config = stressor_config
        self.mitigation_lib = mitigation_lib
        self.poe_graph = poe_graph
        self.active_stressors = []

    def assess_stressors(self):
        """Asks user to identify active stressors based on primary activity categories."""
        print("\n--- Stressor Assessment (Main Categories) ---")
        print("Please indicate if the following main activities/categories are relevant to your project.")

        for activity_key in PoEAnalysis.PRIMARY_ACTIVITIES:
            if activity_key not in self.stressor_config.data:
                # print(f"Info: Predefined primary activity '{activity_key}' not found in current '{STRESSORS_FILE}'. Skipping.")
                continue

            if ask_yes_no(f"\nIs the activity '{activity_key}' relevant to your project? (yes/no): "):
                self.active_stressors.append(activity_key)
        
        if not self.active_stressors:
            print("\nNo main activities were identified as relevant.")
        else:
            print("\nThe following main activities were identified as relevant:")
            for s in self.active_stressors:
                print(f"  - {s}")

    def identify_mitigation(self):
        """Displays mitigation measures for active main activities."""
        if not self.active_stressors:
            print("\nNo active main activities to identify mitigation for.")
            return
        print("\n--- Mitigation Measures ---")
        for stressor_category in self.active_stressors:
            print(f"\nMitigation for: {stressor_category}")
            print(self.mitigation_lib.get_text(stressor_category))

    def show_pathways(self):
        """Identifies and displays pathways of effects for active main activities and visualizes the graph."""
        if not self.active_stressors:
            print("\nNo active main activities to show pathways for.")
            print("Displaying the full potential pathways graph...")
            self.poe_graph.visualize([]) # Visualize with no active stressors highlighted
            return

        print("\n--- Pathways of Effects ---")
        paths = self.poe_graph.get_paths(self.active_stressors)
        if not paths:
            print(f"No pathways identified from the selected main activities: {', '.join(self.active_stressors)} to terminal endpoints.")
        else:
            print(f"Identified Pathways from selected main activities ({', '.join(self.active_stressors)}):")
            unique_paths_as_tuples = sorted(list(set(tuple(p) for p in paths))) # Sort for consistent order
            for i, path_tuple in enumerate(unique_paths_as_tuples):
                print(f"  {i+1}. {' -> '.join(path_tuple)}")
        
        self.poe_graph.visualize(self.active_stressors)

# --- Main Execution ---
def main():
    """Main function to run the PoE analysis tool."""
    print("Initializing Pathways of Effects Analysis Tool...")

    # Check and create dummy STRESSORS_FILE if not found
    if not os.path.exists(STRESSORS_FILE):
        print(f"Error: Stressors file '{STRESSORS_FILE}' not found.")
        dummy_data = {}
        # Populate with primary activities as keys and generic effects
        for pa in PoEAnalysis.PRIMARY_ACTIVITIES:
            generic_effect = f"Generic Effect from {pa}"
            terminal_endpoint = f"Terminal Endpoint for {pa}"
            dummy_data[pa] = [generic_effect]
            dummy_data[generic_effect] = [terminal_endpoint]
            dummy_data[terminal_endpoint] = []
        
        # Add a common endpoint if not covered
        if "Potential direct or indirect impairment of the habitat capacity to support one or more life processes" not in dummy_data:
             dummy_data["Potential direct or indirect impairment of the habitat capacity to support one or more life processes"] = []

        with open(STRESSORS_FILE, 'w', encoding='utf-8') as f:
            json.dump(dummy_data, f, indent=2)
        print(f"A dummy '{STRESSORS_FILE}' has been created with primary activities. Please review or replace it with your actual data.")

    # Check and create MITIGATION_DIR if not found
    if not os.path.exists(MITIGATION_DIR):
        print(f"Warning: Mitigation directory '{MITIGATION_DIR}' does not exist. Creating it.")
        os.makedirs(MITIGATION_DIR, exist_ok=True)
        # Create a dummy mitigation file for one primary activity
        example_activity_key = PoEAnalysis.PRIMARY_ACTIVITIES[0] if PoEAnalysis.PRIMARY_ACTIVITIES else "Example_Activity"
        example_activity_filename = example_activity_key.replace('/', '_').replace('\\', '_') + ".txt"
        with open(os.path.join(MITIGATION_DIR, example_activity_filename), 'w', encoding='utf-8') as f:
            f.write(f"This is a sample mitigation measure for '{example_activity_key}'.")
        print(f"A dummy mitigation file '{example_activity_filename}' has been created in '{MITIGATION_DIR}'.")

    try:
        stressor_config = StressorConfig(STRESSORS_FILE)
        mitigation_lib = MitigationLibrary(MITIGATION_DIR)
        poe_graph = PoEGraph(stressor_config.data) 
        analysis = PoEAnalysis(stressor_config, mitigation_lib, poe_graph)

        analysis.assess_stressors()
        analysis.show_pathways() 
        analysis.identify_mitigation()
        
        print("\nPathways of Effects Analysis Tool finished.")

    except FileNotFoundError as e:
        print(f"ERROR: A required file was not found: {e}")
    except json.JSONDecodeError as e:
        print(f"ERROR: Could not decode '{STRESSORS_FILE}'. Please ensure it is valid JSON: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()