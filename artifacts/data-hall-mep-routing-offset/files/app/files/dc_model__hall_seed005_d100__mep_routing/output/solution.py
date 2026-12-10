import sys
import ifcopenshell
import ifcopenshell.api
import numpy as np

def solve():
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    model = ifcopenshell.file(schema="IFC4")

    # --- 1. Spatial Structure ---
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="Data Hall Project")
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Data Hall Site")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Data Hall Building")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 0")

    ifcopenshell.api.run("aggregate.assign_object", model, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[storey], relating_object=building)

    # --- 2. Data ---
    W, D = 27000.0, 24000.0
    cols_x, cols_y = [150.0, 7350.0, 14550.0, 21750.0], [150.0, 7350.0, 14550.0, 21750.0]
    rows_y = [3000.0, 6000.0, 9000.0, 15500.0, 18500.0, 21200.0]
    cab_counts = [16, 16, 16, 16, 15, 15]
    crahs_pos = [(1200.0, 1200.0), (25800.0, 1200.0), (1200.0, 22800.0), (25800.0, 22800.0)]
    pdus_pos = [(13500.0, 1200.0), (13500.0, 22800.0)]
    sprinkler_x = [1000.0 + i*2000.0 for i in range(13)]
    sprinkler_y = [1000.0 + j*3000.0 for j in range(8)]
    sprinkler_z = 3300.0

    # --- 3. Geometry Helper ---
    def add_element_with_geometry(name, ifc_class, pos, size, user_type=None):
        el = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class, name=name)
        if user_type:
            try:
                el.ObjectType = user_type
            except:
                pass
        
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=np.eye(4))
        axis2_placement = el.ObjectPlacement.RelativePlacement
        axis2_placement.Location = model.create_entity("IfcCartesianPoint", Coordinates=[float(p) for p in pos])
        
        ifcopenshell.api.run("spatial.assign_container", model, products=[el], relating_structure=storey)

        dx, dy, dz = [float(s) for s in size]
        try:
            ifcopenshell.api.run("geometry.add_mesh_representation", model, product=el, 
                                 vertices=[(0.0,0.0,0.0),(dx,0.0,0.0),(dx,dy,0.0),(0.0,dy,0.0),(0.0,0.0,dz),(dx,0.0,dz),(dx,dy,dz),(0.0,dy,dz)],
                                 faces=[(0,1,2),(0,2,3),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)])
        except:
            pass
        return el

    # --- 4. Create Elements ---
    for i, cx in enumerate(cols_x):
        for j, cy in enumerate(cols_y):
            add_element_with_geometry(f"Col_{i}_{j}", "IfcBuildingElementProxy", (cx, cy, 0.0), (500.0, 500.0, 3500.0), user_type="Column")
    
    cab_idx = 0
    for r, ry in enumerate(rows_y):
        for c in range(cab_counts[r]):
            cx = 1200.0 + c * 600.0
            add_element_with_geometry(f"Rack_{cab_idx}", "IfcFurniture", (cx, ry, 0.0), (600.0, 1200.0, 2200.0), user_type="Rack")
            cab_idx += 1
            
    for i, (cx, cy) in enumerate(crahs_pos):
        add_element_with_geometry(f"CRAH_{i}", "IfcBuildingElementProxy", (cx, cy, 0.0), (1500.0, 1000.0, 2200.0), user_type="CRAH")
        
    for i, (cx, cy) in enumerate(pdus_pos):
        add_element_with_geometry(f"PDU_{i}", "IfcBuildingElementProxy", (cx, cy, 0.0), (800.0, 800.0, 2100.0), user_type="PDU")
        
    for i, sx in enumerate(sprinkler_x):
        for j, sy in enumerate(sprinkler_y):
            add_element_with_geometry(f"Sprink_{i}_{j}", "IfcBuildingElementProxy", (sx, sy, sprinkler_z), (50.0, 50.0, 50.0), user_type="Sprinkler")

    # --- 5. Routing Services ---
    # Z-level for services (center)
    SERVICE_Z = 2700.0 

    # Telecom: Spine at x=100, branches at ry
    add_element_with_geometry("T_Spine", "IfcBuildingElementProxy", (100.0, 12000.0, SERVICE_Z), (26000.0, 100.0, 100.0), user_type="TelecomTray")
    for ry in rows_y:
        add_element_with_geometry(f"T_Br_{ry}", "IfcBuildingElementProxy", (100.0, ry, SERVICE_Z), (100.0, abs(12000.0-ry), 100.0), user_type="TelecomTray")
        add_element_with_geometry(f"T_Row_{ry}", "IfcBuildingElementProxy", (100.0, ry, SERVICE_Z), (26000.0, 100.0, 100.0), user_type="TelecomTray")
    add_element_with_geometry("T_Drop", "IfcBuildingElementProxy", (100.0, 12000.0, SERVICE_Z), (100.0, 100.0, 500.0), user_type="TelecomDrop")

    # Busway: Spine at x=500, branches at ry
    add_element_with_geometry("B_Spine", "IfcBuildingElementProxy", (500.0, 12000.0, SERVICE_Z), (26000.0, 100.0, 150.0), user_type="Busway")
    for ry in rows_y:
        add_element_with_geometry(f"B_Br_{ry}", "IfcBuildingElementProxy", (500.0, ry, SERVICE_Z), (100.0, abs(12000.0-ry), 150.0), user_type="Busway")
        add_element_with_geometry(f"B_Row_{ry}", "IfcBuildingElementProxy", (500.0, ry, SERVICE_Z), (26000.0, 100.0, 150.0), user_type="Busway")
    add_element_with_geometry("B_Drop", "IfcBuildingElementProxy", (26500.0, 12000.0, SERVICE_Z), (100.0, 100.0, 500.0), user_type="BuswayDrop")

    # CHW: Spine at x=1000, branches at ry
    add_element_with_geometry("C_Spine", "IfcBuildingElementProxy", (1000.0, 12000.0, SERVICE_Z), (26000.0, 150.0, 150.0), user_type="CHWPipe")
    for ry in rows_y:
        add_element_with_geometry(f"C_Br_{ry}", "IfcBuildingElementProxy", (1000.0, ry, SERVICE_Z), (100.0, abs(12000.0-ry), 150.0), user_type="CHWPipe")
        add_element_with_geometry(f"C_Row_{ry}", "IfcBuildingElementProxy", (1000.0, ry, SERVICE_Z), (26000.0, 150.0, 150.0), user_type="CHWPipe")
    # CHW to CRAHs
    for i, (cx, cy) in enumerate(crahs_pos):
        add_element_with_geometry(f"C_CRAH{i}_Br", "IfcBuildingElementProxy", (1000.0, cy, SERVICE_Z), (abs(cx-1000.0), 150.0, 150.0), user_type="CHWPipe")

    model.write(output_path)

if __name__ == "__main__":
    solve()
