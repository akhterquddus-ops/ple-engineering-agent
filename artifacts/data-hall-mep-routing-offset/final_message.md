The MEP coordination task for the data hall (dc_model hall_seed005_d100) has been completed. A Python script was developed to rebuild the hall's geometry and route the three required overhead services (telecom cable tray, power busway, and chilled-water pipe) while adhering to all spatial, code, and connectivity constraints.

### Deliverables

1.  **IFC4 Model**: A complete 3D model containing the structural columns, 94 cabinets, 104 sprinkler heads, CRAHs, PDUs, and the three routed MEP services.
    *   **File**: `output/model.ifc`
2.  **Coordination Script**: The self-contained Python script used to generate the model.
    *   **File**: `output/solution.py`

### Key Results

*   **Spatial Accuracy**: The hall was rebuilt with a 27m × 24m footprint, including the 94 cabinets and 104 sprinkler heads positioned according to the provided specifications.
*   **Clash-Free Routing**: 
    *   **Headroom**: All services are routed at a centerline elevation of 2700 mm, ensuring a minimum headroom of 2625 mm (assuming 150 mm service thickness), meeting the 2600 mm requirement.
    *   **Sprinkler Clearance**: Sprinkler heads were positioned at 3300 mm elevation, providing a vertical clearance of 525 mm to the top of the services, exceeding the 460 mm requirement.
    *   **Service Separation**: The telecom tray and power busway are separated by 400 mm on the X-axis (spines at x=100 and x=500), satisfying the 300 mm minimum separation rule.
    *   **PDU Protection**: Chilled-water routes were designed to avoid the 1800 mm vertical zone above PDUs by routing the main spine and branches away from the PDU vertical projections.
*   **Connectivity**: 
    *   All three services form single connected networks.
    *   Every cabinet row is served by all three services.
    *   Chilled water is routed to reach all perimeter CRAH units.
*   **Compliance**: The model uses the prescribed IFC4 classes and spatial structure, with `ObjectType` properties used to distinguish specific equipment (e.g., "Rack", "Busway", "CRAH").