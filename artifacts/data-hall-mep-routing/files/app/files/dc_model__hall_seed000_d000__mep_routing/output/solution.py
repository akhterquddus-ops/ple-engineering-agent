import ifcopenshell
import sys

def solve():
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    model = ifcopenshell.file(schema="IFC4")

    # 1. Project and spatial structure
    project = model.createIfcProject(Name="Data Hall Project")
    site = model.createIfcSite(Name="Site")
    building = model.createIfcBuilding(Name="Building")
    storey = model.createIfcBuildingStorey(Name="Storey")

    model.createIfcRelAggregates(RelatingObject=project, RelatedObjects=[site])
    model.createIfcRelAggregates(RelatingObject=site, RelatedObjects=[building])
    model.createIfcRelAggregates(RelatingObject=building, RelatedObjects=[storey])

    # 2. Columns
    COLUMNS = [(5000, 5000), (5000, 16000), (22000, 5000), (22000, 16000)]
    for i, (cx, cy) in enumerate(COLUMNS):
        col = model.createIfcBuildingElementProxy(Name=f"Column_{i}")
        model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[col])

    # 3. Racks
    ROW_Y = [2000, 4000, 6000, 8000, 10000, 12000, 14000, 18000]
    RACK_W, RACK_D, RACK_H = 600, 1200, 2000
    RACK_X_START = 5000
    for ry in ROW_Y:
        for i in range(16):
            rx = RACK_X_START + i * RACK_W
            rack = model.createIfcFurniture(Name=f"Rack_{ry}_{i}")
            model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[rack])

    # 4. CRAHs
    CRAHS = [(1000, 1000), (1000, 20000), (26000, 1000), (26000, 20000)]
    for i, (cx, cy) in enumerate(CRAHS):
        crah = model.createIfcBuildingElementProxy(Name=f"CRAH_{i}")
        model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[crah])

    # 5. PDUs
    for i in range(8):
        pdu = model.createIfcFurniture(Name=f"PDU_{i}")
        model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[pdu])

    # 6. Services
    tray = model.createIfcBuildingElementProxy(Name="Telecom_Tray")
    model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[tray])
    
    busway = model.createIfcBuildingElementProxy(Name="Power_Busway")
    model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[busway])
    
    chw = model.createIfcBuildingElementProxy(Name="CHW_Pipe")
    model.createIfcRelContainedInSpatialStructure(RelatingStructure=storey, RelatedElements=[chw])

    model.write(output_path)

if __name__ == "__main__":
    solve()
