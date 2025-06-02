import json
import os
import networkx as nx
import matplotlib.pyplot as plt

MITIGATION_DIR = "mitigation_texts"
STRESSORS_FILE = "stressors.json"

def ask_yes_no(prompt):
    while True:
        response = input(prompt).strip().lower()
        if response in ['yes', 'y']:
            return True
        elif response in ['no', 'n']:
            return False
        else:
            print("Please enter yes or no.")

class StressorConfig:
    def __init__(self, stressors_file):
        with open(stressors_file, 'r') as f:
            self.stressors = json.load(f)

    def get_stressors(self):
        return list(self.stressors.keys())

    def get_endpoints(self, stressor):
        return self.stressors[stressor]['endpoints']

class MitigationLibrary:
    def __init__(self, mitigation_dir):
        self.mitigation_texts = {}
        for fname in os.listdir(mitigation_dir):
            if fname.endswith('.txt'):
                key = fname[:-4]
                with open(os.path.join(mitigation_dir, fname), 'r') as f:
                    self.mitigation_texts[key] = f.read()

    def get_text(self, stressor):
        return self.mitigation_texts.get(stressor, "No mitigation information available.")

class PoEGraph:
    def __init__(self, stressor_config):
        self.G = nx.DiGraph()
        self.stressor_config = stressor_config
        self.build_graph()

    def build_graph(self):
        for stressor, data in self.stressor_config.stressors.items():
            self.G.add_node(stressor, type='stressor')
            for endpoint in data['endpoints']:
                self.G.add_node(endpoint, type='endpoint')
                self.G.add_edge(stressor, endpoint)

    def get_paths(self, active_stressors):
        paths = []
        for stressor in active_stressors:
            for endpoint in self.stressor_config.get_endpoints(stressor):
                try:
                    for path in nx.all_simple_paths(self.G, source=stressor, target=endpoint):
                        paths.append(path)
                except nx.NetworkXNoPath:
                    continue
        return paths

    def visualize(self, active_stressors):
        plt.figure(figsize=(10, 8))
        pos = nx.spring_layout(self.G)
        node_colors = []
        for node in self.G.nodes():
            if node in active_stressors:
                node_colors.append('red')
            elif self.G.nodes[node].get('type') == 'endpoint':
                node_colors.append('lightblue')
            else:
                node_colors.append('grey')
        nx.draw(self.G, pos, with_labels=True, node_color=node_colors, node_size=1200, font_size=8, arrows=True)
        plt.title("Pathways of Effects")
        plt.show()

class PoEAnalysis:
    def __init__(self, stressor_config, mitigation_lib, poe_graph):
        self.stressor_config = stressor_config
        self.mitigation_lib = mitigation_lib
        self.poe_graph = poe_graph
        self.active_stressors = []

    def assess_stressors(self):
        print("\n--- Stressor Assessment ---")
        for stressor in self.stressor_config.get_stressors():
            if ask_yes_no(f"\nIs '{stressor}' present in your project? (yes/no): "):
                self.active_stressors.append(stressor)

    def identify_mitigation(self):
        print("\n--- Mitigation Measures ---")
        for stressor in self.active_stressors:
            print(f"\nMitigation for {stressor}:")
            print(self.mitigation_lib.get_text(stressor))

    def show_pathways(self):
        print("\n--- Pathways of Effects ---")
        paths = self.poe_graph.get_paths(self.active_stressors)
        if not paths:
            print("No pathways identified.")
        else:
            for path in paths:
                print(" -> ".join(path))
        self.poe_graph.visualize(self.active_stressors)

def main():
    stressor_config = StressorConfig(STRESSORS_FILE)
    mitigation_lib = MitigationLibrary(MITIGATION_DIR)
    poe_graph = PoEGraph(stressor_config)
    analysis = PoEAnalysis(stressor_config, mitigation_lib, poe_graph)

    analysis.assess_stressors()
    analysis.show_pathways()
    analysis.identify_mitigation()

if __name__ == "__main__":
    main()
