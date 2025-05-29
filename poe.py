import networkx as nx
import matplotlib.pyplot as plt
import os
import json
from datetime import datetime
import textwrap

class PathwaysOfEffectsAnalysis:
    """
    A tool for conducting Pathways of Effects (PoE) analysis for projects involving
    use of machinery on land and alteration of riparian vegetation based on
    Fisheries and Oceans Canada's framework.
    """
    
    def __init__(self):
        # Create directed graph representing the pathways of effects
        self.graph = nx.DiGraph()
        self.build_poe_graph()
        
        # Variables to store analysis data
        self.project_info = {}
        self.active_stressors = {}
        self.mitigation_measures = {}
        self.active_pathways = []
        
        self.risk_scores = {}
        self.recommendations = []
    
    def build_poe_graph(self):
        """Build the complete Pathways of Effects graph structure."""
        # Add main activity node
        self.graph.add_node("Use of Machinery on Land / Alteration of Riparian Vegetation", 
                           node_type="activity")
        
        # Add stressors (first level effects)
        stressors = [
            # Use of machinery on land/alteration of riparian vegetation stressors
            "Increased input of woody material", #1
            "Altered groundwater flows to surface waters", #2
            "Decrease in shade", #3
            "Altered external nutrient/energy inputs", #4
            "Decrease in aquatic organic structure", #5
            "Bank and slope instability and exposed soils", #6
            "Alteration of slopes and banks", #7
            "Altered land drainage patterns", #8
            "Introduction of oil, grease, fuels, other deleterious substances" #9  
            
            # Use of machinery in water stressors
            "Trampling of less motile species and life stages", #10
            "Trampling of aquatic vegetation", #11
            "Substrate compaction", #12
            "Introduction of oil, grease, fuels, other deleterious substances", #9 Pathway mismatch between POE diagrams
            "Substrate disturbance" #13 Pathway mismatch between POE diagrams
        
            # Placement of materials in water stressors
            "Turbines/water intakes" # 14
            "Smothering of bed/sea floor" # 15
            "Barrier (no fill)" #16
            "Change in channel morphology or shoreline morphology" # 17
            "Infilling (partial or complete)" # 18
            "See water level/flow modification pathway"

            # Removal of Materials (including aquatic vegetation) from Water stressors
            "Change or loss of habitat structure and cover" # 19
            "Stranding" # 20
            "Entrainment of fish" #21
            "Substrate disturbance" #13
            "Change in channel morphology or shoreline morphology" # 17
            "Decrease in food supply" # 18
            "Decrease in primary productivity" # 19 (see 4.1)

            # Water level/flow modification stressors
            "Scouring of the channel bed and bank/shoreline erosion" # 20
            "Altered sediment supply" # 21
            "Altered migration patterns (avoidance behaviour) and access to habitat" # 22
            "Displacement or standing of fish" # 23
            "Altered water temperature" # 24
            "Change or loss of wetted area" # 25
            "Change or loss of habitat structure and cover" # 26
        ]

        for stressor in stressors:
            self.graph.add_node(stressor, node_type="stressor")
            self.graph.add_edge("Use of Machinery on Land / Alteration of Riparian Vegetation", stressor)
        
        # 1. Increased input of woody material
        self.add_effect("Increased input of woody material", "See other Pathway")

        # 2. Altered groundwater flows to surface waters
        self.add_effect("Altered groundwater flows to surface waters", "Decrease in baseflow") # 2.1
        #   2.1 Decrease in baseflow
        self.add_effect("Decrease in baseflow", "Altered water quantity") # Effect end point
        self.add_effect("Decrease in baseflow", "Decrease in food supply") # Effect end point
        self.add_effect("Decrease in baseflow", "Altered water temperature") # Effect end point
        self.add_effect("Decrease in baseflow", "Decrease in habitat access") # 2.1.1
        self.add_effect("Decrease in baseflow", "Change or loss of wetted area") # Pressure End Point
        #       2.1.1 Decrease in habitat access
        self.add_effect("Decrease in habitat access", "Change or loss of fish passage") # Pressure End Point

        # 3. Decrease in shade
        self.add_effect("Decrease in shade", "Altered water temperature") # Effect end point

        # 4. Altered external nutrients/energy inputs
        self.add_effect("Altered external nutrient/energy inputs", "Altered primary productivity") #4.1
        #   4.1 Altered primary productivity
        self.add_effect("Altered primary productivity", "Decrease in food supply") # Effect end point

        # 5. Decrease of aquatic organic structure
        self.add_effect("Decrease of aquatic organic structure", "Change or loss of habitat structure and cover") # Pressure end point

        # 6. Bank and slope instability and exposed soils
        self.add_effect("Bank and slope instability and exposed soils", "Increase in erosion and runoff") #6.1
        #   6.1 Increase in erosion and runoff
        self.add_effect("Increase in eroson and runoff", "Deposit of deleterious substances/sediment") # 6.1.1 and 6.1.2
        #       6.1.1 Deposit of deleterious substances/sediment
        self.add_effect("Deposit of deleterious substances/sediment", "Sedimentation of fish habitat") # Pressure End Point
        #       6.1.2 Deposit of deleterious substances/sediment
        self.add_effect("Deposit of deleterious substances/sediment", "Decrease in water quality") # 6.1.2.1
        #           6.1.2.1 Decrease in water quality
        self.add_effect("Decrease in water quality", "Sedimentation of fish habitat") # Pressure End Point

        # 7. Alteration of slopes and banks
        #   7.1 Alteration of slopes and banks
        self.add_effect("Alteration of slopes and banks", "Bank and slope instability and exposed soils") # 6
        #   7.2 Alteration of slopes and banks
        self.add_effect("Alteration of slopes and banks", "Decrease in water quality") # 6.1.2.1
        #   7.3 Alteration of slopes and banks
        self.add_effect("Alteration of slopes and banks", "Change or loss of habitat structure and cover") # Pressure end point

        # 8. Alteration of land drainage patterns
        #   8.1 Alteration of slopes and banks
        self.add_effect("Alteration of slopes and banks", "Bank and slope instability and exposed soils") # 6
        #   8.2 Alteration of slopes amd banks
        self.add_effect("Alteration of slopes and banks", "Altered water quantity") # Effect end point
        #   8.3 Altered water temperature
        self.add_effect("Alteration of slopes and banks", "Altered water temperature") # Effect end point

        # 9. Introduction of oil, grease, fuels, other deleterious substances
        self.add_effect("Introduction of oil, grease, fuels, other deleterious substances", "Deposit of deleterious substances/sediment") # 6.1.1 and 6.1.2

        # 10. Trampling of less motile species and life stages
        self.add_effect("Trampling of less motile species and life stages", "Sublethal effects and/or mortality") # Pressure end point

        # 11. Trampling of aquatic vegeation
        self.add_effect("Trampling of aquatic vegeation", "Change or loss of habitat structure and cover") # Pressure end point

        # 12. Substrate compaction
        #   12.1 Substrate compaction
        self.add_effect("Substrate compaction", "Loss of interstatial space") # 12.1.1 - 12.1.3
        #       12.1.1 Loss of interstatial space
        self.add_effect("Loss of interstatial space", "Sublethal effects and/or mortality") # Pressure end point
        #       12.1.2 Loss of interstatial space
        self.add_effect("Loss of interstatial space", "Change or loss of habitat structure and cover") # Pressure end point
        #       12.1.3 Loss of interstatial space
        self.add_effect("Loss of interstatial space", "Decrease in food supply") # Effect end point

        # 13. Substrate disturbance
        #   13.1 Resuspension of contaminants
        self.add_effect("Resuspension of contaminants", "Decrease in water quality") # 6.1.2.1
        #   13.2 Resuspension of sediment
        #       13.2.1 Resuspension of sediment
        self.add_effect("Resuspension of sediment", "Decrease in water quality") # 6.1.2.1
        #       13.2.2 Resuspension of sediment
        self.add_effect("Resuspension of sediment", "Sedimentation of fish habitat") # Pressure end point

        # Terminal effect nodes (endpoints)
        endpoints = [
            "Change or loss of wetted area",
            "Change or loss of fish passage",
            "Sedimentation of fish habitat",
            "Change or loss of riparian habitat",
            "Change or loss of habitat structure and cover"
        ]
        
        # Final endpoint - potential impact on fish habitat
        self.graph.add_node("Potential impact on fish habitat", node_type="endpoint")
        
        for node in endpoints:
            self.graph.add_node(node, node_type="endpoint")
            self.graph.add_edge(node, "Potential impact on fish habitat")
    
    def add_effect(self, cause, effect):
        """Add an effect node and connect it to its cause."""
        if effect not in self.graph:
            self.graph.add_node(effect, node_type="effect")
        self.graph.add_edge(cause, effect)
    
    def collect_project_info(self):
        """Collect basic information about the project."""
        print("\n===== PROJECT INFORMATION =====")
        project_name = input("Project name: ")
        project_location = input("Project location: ")
        project_description = input("Brief project description: ")
        assessment_date = datetime.now().strftime("%Y-%m-%d")
        assessor_name = input("Assessor name: ")
        
        self.project_info = {
            "name": project_name,
            "location": project_location,Change or loss of habitat structure and cover
            "description": project_description,
            "date": assessment_date,
            "assessor": assessor_name
        }
        
        print("\nProject information recorded.")
    
    def assess_stressors(self):
        """Assess which stressors are applicable to the project."""
        print("\n===== STRESSOR ASSESSMENT =====")
        print("For each potential stressor, indicate if it applies to your project.")
        
        stressors = [n for n, attr in self.graph.nodes(data=True) 
                    if attr.get('node_type') == 'stressor']
        
        self.active_stressors = {}
        for stressor in stressors:
            print(f"\n{stressor}")
            response = input("Is this stressor present in your project? (yes/no): ").strip().lower()
            is_active = response == 'yes' or response == 'y'
            self.active_stressors[stressor] = is_active
            
            if is_active:
                # Ask for additional details if stressor is present
                magnitude = self.get_valid_input(
                    f"  Magnitude of {stressor}? (low/medium/high): ",
                    ["low", "medium", "high"]
                )
                
                duration = self.get_valid_input(
                    f"  Duration of {stressor}? (temporary/permanent): ",
                    ["temporary", "permanent"]
                )
                
                certainty = self.get_valid_input(
                    f"  Certainty of occurrence? (possible/likely/certain): ",
                    ["possible", "likely", "certain"]
                )
                
                self.active_stressors[f"{stressor}_magnitude"] = magnitude
                self.active_stressors[f"{stressor}_duration"] = duration
                self.active_stressors[f"{stressor}_certainty"] = certainty
                
                # Ask for details about the stressor
                details = input(f"  Additional details about this stressor (optional): ")
                if details:
                    self.active_stressors[f"{stressor}_details"] = details
    
    def get_valid_input(self, prompt, valid_options):
        """Get user input and validate it against a list of valid options."""
        while True:
            response = input(prompt).strip().lower()
            if response in valid_options:
                return response
            else:
                print(f"Invalid input. Please enter one of: {', '.join(valid_options)}")
        
    def load_mitigation_text(delf, stressor_key):
        file_path = f"mitigation_texts/{stressor_key}.txt"
        try:
            with open(file_path, 'r') as f:
                return f.read()
        except FileNotFoundError:
            return "No mitigation text available for this stressor."    
        
    def identify_mitigation_measures(self):
        """Collect mitigation measures for active stressors."""
        print("\n===== MITIGATION MEASURES =====")
        print("For each active stressor, please specify mitigation measures:")
        
        self.mitigation_measures = {}
        for stressor, is_active in self.active_stressors.items():
            if is_active and "_" not in stressor:
                print(f"\n{stressor}")
                # Load and display the mitigation text
                mitigation_text = self.load_mitigation_text(stressor.replace(" ", "_").lower())
                print(mitigation_text)
                # Proceed to ask for user input as before
    
    def trace_active_pathways(self):
        """Trace pathways from active stressors to endpoints."""
        self.active_pathways = []
        
        for stressor, is_active in self.active_stressors.items():
            if is_active and "_" not in stressor:
                # Get all simple paths from this stressor to the final endpoint
                try:
                    paths = list(nx.all_simple_paths(
                        self.graph, 
                        stressor, 
                        "Potential impact on fish habitat"
                    ))
                    
                    for path in paths:
                        # Add stressor details to each path
                        magnitude = self.active_stressors.get(f"{stressor}_magnitude", "unknown")
                        duration = self.active_stressors.get(f"{stressor}_duration", "unknown")
                        certainty = self.active_stressors.get(f"{stressor}_certainty", "unknown")
                        
                        self.active_pathways.append({
                            "path": path,
                            "stressor": stressor,
                            "magnitude": magnitude,
                            "duration": duration,
                            "certainty": certainty
                        })
                except nx.NetworkXNoPath:
                    print(f"Warning: No path found from {stressor} to endpoints")
        
        print(f"\nIdentified {len(self.active_pathways)} potential effect pathways.")
    
    def calculate_risk_scores(self):
        """Calculate risk scores for each endpoint based on active pathways and mitigation."""
        # Initialize scores for all endpoints
        self.risk_scores = {
            node: 0 for node, attr in self.graph.nodes(data=True) 
            if attr.get('node_type') == 'endpoint' and node != "Potential impact on fish habitat"
        }
        
        # Scoring factors
        magnitude_scores = {"low": 1, "medium": 2, "high": 3, "unknown": 2}
        duration_scores = {"temporary": 1, "permanent": 3, "unknown": 2}
        certainty_scores = {"possible": 0.7, "likely": 0.85, "certain": 1.0, "unknown": 0.85}
        
        effectiveness_scores = {"low": 0.8, "medium": 0.5, "high": 0.2, "unknown": 0.8}
        implementation_scores = {"low": 0.8, "medium": 0.5, "high": 0.2, "unknown": 0.5}
        
        for path_info in self.active_pathways:
            path = path_info["path"]
            stressor = path_info["stressor"]
            
            # Find the endpoint in this path
            endpoint = None
            for node in path:
                if self.graph.nodes[node].get('node_type') == 'endpoint' and node != "Potential impact on fish habitat":
                    endpoint = node
                    
                    # Calculate base score from magnitude, duration, and certainty
                    magnitude_score = magnitude_scores[path_info["magnitude"]]
                    duration_score = duration_scores[path_info["duration"]]
                    certainty_score = certainty_scores[path_info["certainty"]]
                    
                    base_score = magnitude_score * duration_score * certainty_score
                    
                    # Apply mitigation factor if available
                    mitigation_factor = 1.0
                    if stressor in self.mitigation_measures:
                        mitigation = self.mitigation_measures[stressor]
                        effectiveness = mitigation["effectiveness"]
                        implementation = mitigation["implementation"]
                        
                        effectiveness_factor = effectiveness_scores.get(effectiveness, 0.8)
                        implementation_factor = implementation_scores.get(implementation, 0.5)
                        
                        # Combined mitigation factor
                        mitigation_factor = effectiveness_factor * implementation_factor
                    
                    # Calculate final score and add to endpoint
                    final_score = base_score * mitigation_factor
                    self.risk_scores[endpoint] += final_score
        
        # Round scores to one decimal place
        self.risk_scores = {k: round(v, 1) for k, v in self.risk_scores.items()}
        
        print("\n===== RISK ASSESSMENT RESULTS =====")
        for endpoint, score in self.risk_scores.items():
            risk_level = self.get_risk_level(score)
            print(f"{endpoint}: {score} ({risk_level} RISK)")
    
    def get_risk_level(self, score):
        """Convert a numerical risk score to a risk level category."""
        if score > 5:
            return "HIGH"
        elif score > 2:
            return "MEDIUM"
        elif score > 0:
            return "LOW"
        else:
            return "NEGLIGIBLE"
    
    def generate_recommendations(self):
        """Generate recommendations based on risk scores."""
        self.recommendations = []
        
        # Sort endpoints by risk score (highest first)
        sorted_endpoints = sorted(self.risk_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Endpoint-specific recommendations
        for endpoint, score in sorted_endpoints:
            if score > 5:
                self.recommendations.append(f"HIGH RISK to {endpoint}: Consider project redesign or significant additional mitigation.")
            elif score > 2:
                self.recommendations.append(f"MEDIUM RISK to {endpoint}: Implement robust mitigation measures and monitoring.")
            elif score > 0:
                self.recommendations.append(f"LOW RISK to {endpoint}: Standard mitigation measures recommended.")
        
        # Add general recommendations based on active stressors
        general_recs = []
        
        if any(score > 2 for score in self.risk_scores.values()):
            general_recs.append("General Recommendations:")
            
            # Stressor-specific recommendations
            for stressor, is_active in self.active_stressors.items():
                if is_active and "_" not in stressor:
                    if "woody material" in stressor:
                        general_recs.append("- Minimize removal of woody debris and install replacement structures if necessary")
                    
                    if "shade" in stressor:
                        general_recs.append("- Maintain or restore riparian vegetation to provide shade")
                    
                    if "bank" in stressor or "slope" in stressor or "erosion" in stressor:
                        general_recs.append("- Implement comprehensive erosion and sediment control plan")
                        general_recs.append("- Stabilize banks and slopes using bioengineering techniques")
                    
                    if "oil" in stressor or "grease" in stressor or "fuel" in stressor:
                        general_recs.append("- Conduct equipment maintenance away from water")
                        general_recs.append("- Maintain all machinery on site in a clean condition and free of fluid leaks")
                        general_recs.append("- Wash, refuel and service machinery in such a way as to prevent any deleterious substances from entering a water body")
                        general_recs.append("- Store fuel and other materials for the machinery in such a way as to prevent any deleterious substances from entering a water body")
                        general_recs.append("- Dispose of all waste materials on land in a designated area away from the ordinary high water mark of any water body")
                        general_recs.append("- Implement a spill response plan to address potential leaks or spills of deleterious substances")
                    
                    if "drainage" in stressor:
                        general_recs.append("- Maintain natural drainage patterns or implement proper stormwater management")
            
            # Standard recommendations
            general_recs.append("- Consider timing windows to avoid sensitive fish life stages")
            general_recs.append("- Minimize riparian vegetation removal")
            general_recs.append("- Restore disturbed areas promptly")
            general_recs.append("- Monitor effectiveness of mitigation measures")
        
        # Add general recommendations if any were generated
        if general_recs:
            self.recommendations.extend(general_recs)
        
        print("\n===== RECOMMENDATIONS =====")
        for recommendation in self.recommendations:
            print(recommendation)
    
    def visualize_pathways(self):
        """Visualize the active pathways in the effects graph."""
        try:
            # Check if we have any active pathways to visualize
            if not self.active_pathways:
                print("No active pathways to visualize.")
                return
            
            # Create a subgraph containing only active pathways
            active_nodes = set()
            for path_info in self.active_pathways:
                active_nodes.update(path_info["path"])
            
            subgraph = self.graph.subgraph(active_nodes)
            
            # Set up the plot
            plt.figure(figsize=(14, 10))
            
            # Use hierarchical layout if possible, otherwise fall back to spring layout
            try:
                pos = nx.nx_agraph.graphviz_layout(subgraph, prog='dot', args='-Grankdir=LR')
            except:
                pos = nx.spring_layout(subgraph, seed=42)
            
            # Color nodes by type
            node_colors = []
            for node in subgraph.nodes():
                node_type = subgraph.nodes[node].get('node_type', '')
                if node_type == 'stressor':
                    node_colors.append('lightcoral')
                elif node_type == 'effect':
                    node_colors.append('lightskyblue')
                elif node_type == 'endpoint':
                    node_colors.append('lightgreen')
                else:
                    node_colors.append('lightgray')
            
            # Draw nodes
            nx.draw_networkx_nodes(subgraph, pos, node_size=2000, node_color=node_colors, alpha=0.8)
            
            # Create wrapped labels for better display
            labels = {}
            for node in subgraph.nodes():
                if len(node) > 20:
                    labels[node] = '\n'.join(textwrap.wrap(node, width=20))
                else:
                    labels[node] = node
                    
            nx.draw_networkx_labels(subgraph, pos, labels=labels, font_size=8)
            
            # Draw edges
            nx.draw_networkx_edges(subgraph, pos, arrows=True, arrowsize=20)
            
            plt.title("Active Pathways of Effects", fontsize=16)
            plt.axis("off")
            
            # Create output directory if it doesn't exist
            os.makedirs("output", exist_ok=True)
            
            # Save the figure
            output_file = f"output/{self.project_info['name'].replace(' ', '_')}_pathways.png"
            plt.savefig(output_file, dpi=300, bbox_inches="tight")
            plt.close()
            
            print(f"\nPathways visualization saved as '{output_file}'")
        except Exception as e:
            print(f"Error generating visualization: {e}")
            print("Continuing with analysis...")
    
    def generate_report(self):
        """Generate a comprehensive report of the analysis."""
        # Create output directory if it doesn't exist
        os.makedirs("output", exist_ok=True)
        
        # Create report filename
        report_file = f"output/{self.project_info['name'].replace(' ', '_')}_report.txt"
        
        report = []
        
        # Project information
        report.append("# PATHWAYS OF EFFECTS ANALYSIS REPORT")
        report.append(f"\n## PROJECT INFORMATION")
        report.append(f"Project Name: {self.project_info['name']}")
        report.append(f"Location: {self.project_info['location']}")
        report.append(f"Description: {self.project_info['description']}")
        report.append(f"Assessment Date: {self.project_info['date']}")
        report.append(f"Assessor: {self.project_info['assessor']}")
        
        # Active stressors
        report.append("\n## IDENTIFIED STRESSORS")
        for stressor, is_active in self.active_stressors.items():
            if is_active and "_" not in stressor:
                magnitude = self.active_stressors.get(f"{stressor}_magnitude", "unknown")
                duration = self.active_stressors.get(f"{stressor}_duration", "unknown")
                certainty = self.active_stressors.get(f"{stressor}_certainty", "unknown")
                details = self.active_stressors.get(f"{stressor}_details", "")
                
                report.append(f"- {stressor}")
                report.append(f"  - Magnitude: {magnitude}")
                report.append(f"  - Duration: {duration}")
                report.append(f"  - Certainty: {certainty}")
                if details:
                    report.append(f"  - Details: {details}")
        
        # Mitigation measures
        report.append("\n## MITIGATION MEASURES")
        for stressor, info in self.mitigation_measures.items():
            report.append(f"- {stressor}:")
            report.append(f"  - Measures: {info['measures']}")
            report.append(f"  - Expected Effectiveness: {info['effectiveness']}")
            report.append(f"  - Implementation Likelihood: {info['implementation']}")
        
        # Risk assessment
        report.append("\n## RISK ASSESSMENT")
        for endpoint, score in self.risk_scores.items():
            risk_level = self.get_risk_level(score)
            report.append(f"- {endpoint}: {score} ({risk_level} RISK)")
        
        # Recommendations
        report.append("\n## RECOMMENDATIONS")
        for recommendation in self.recommendations:
            report.append(f"- {recommendation}")
        
        # Final notes
        report.append("\n## NOTES")
        report.append("This analysis is based on the Fisheries and Oceans Canada Pathways of Effects framework.")
        report.append("The results should be interpreted by qualified professionals familiar with aquatic ecosystems.")
        
        # Save report to file
        with open(report_file, "w") as f:
            f.write("\n".join(report))
        
        print(f"\nDetailed report saved to '{report_file}'")
    
    def save_project_data(self):
        """Save all project data to a JSON file for future reference."""
        os.makedirs("output", exist_ok=True)
        data_file = f"output/{self.project_info['name'].replace(' ', '_')}_data.json"
        
        # Prepare data for saving
        project_data = {
            "project_info": self.project_info,
            "active_stressors": self.active_stressors,
            "mitigation_measures": self.mitigation_measures,
            "risk_scores": self.risk_scores,
            "recommendations": self.recommendations
        }
        
        # Save to JSON file
        with open(data_file, "w") as f:
            json.dump(project_data, f, indent=2)
        
        print(f"\nProject data saved to '{data_file}'")
    
    def load_project_data(self, filename):
        """Load project data from a JSON file."""
        try:
            with open(filename, "r") as f:
                project_data = json.load(f)
            
            self.project_info = project_data.get("project_info", {})
            self.active_stressors = project_data.get("active_stressors", {})
            self.mitigation_measures = project_data.get("mitigation_measures", {})
            self.risk_scores = project_data.get("risk_scores", {})
            self.recommendations = project_data.get("recommendations", [])
            
            print(f"Project data loaded from '{filename}'")
            return True
        except Exception as e:
            print(f"Error loading project data: {e}")
            return False
    
    def run_analysis(self):
        """Run the complete Pathways of Effects Analysis workflow."""
        print("======================================================")
        print("  PATHWAYS OF EFFECTS ANALYSIS TOOL")
        print("  Based on DFO's 'Use of Machinery on Land / Alteration")
        print("  of Riparian Vegetation' Pathways of Effects diagram")
        print("======================================================")
        
        # Ask if user wants to load existing data or start new assessment
        load_option = input("Do you want to: (1) Start new assessment or (2) Load existing data? Enter 1 or 2: ")
        
        if load_option == "2":
            filename = input("Enter the path to the project data file: ")
            if self.load_project_data(filename):
                # Skip to results if data loaded successfully
                self.visualize_pathways()
                self.generate_report()
                return
        
        # Step 1: Collect project information
        self.collect_project_info()
        
        # Step 2: Assess applicable stressors
        self.assess_stressors()
        
        # Step 3: Identify mitigation measures
        self.identify_mitigation_measures()
        
        # Step 4: Trace active pathways
        self.trace_active_pathways()
        
        # Step 5: Calculate risk scores
        self.calculate_risk_scores()
        
        # Step 6: Generate recommendations
        self.generate_recommendations()
        
        # Step 7: Visualize pathways
        visualize = input("\nGenerate visualization of active pathways? (yes/no): ").strip().lower()
        if visualize == 'yes' or visualize == 'y':
            self.visualize_pathways()
        
        # Step 8: Generate report
        self.generate_report()
        
        # Step 9: Save project data
        save_data = input("\nSave project data for future reference? (yes/no): ").strip().lower()
        if save_data == 'yes' or save_data == 'y':
            self.save_project_data()


def main():
    """Main function to run the PoE analysis tool."""
    try:
        analysis = PathwaysOfEffectsAnalysis()
        analysis.run_analysis()
        
        print("\n======================================================")
        print("  ANALYSIS COMPLETE")
        print("======================================================")
        
    except KeyboardInterrupt:
        print("\nAnalysis canceled by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
