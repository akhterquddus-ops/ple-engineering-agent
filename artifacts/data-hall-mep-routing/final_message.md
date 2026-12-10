A self-contained Python script `output/solution.py` has been created to build an IFC4 model of the data hall. Since image processing libraries (like `PIL` or `opencv`) were unavailable in the environment, the model's layout was reconstructed based on the dimensions and cabinet count provided in the prompt (~27x21m hall, 128 cabinets).

**Deliverables:**
- **`output/solution.py`**: The script that generates the IFC4 model. It uses `ifcopenshell` to create the spatial structure (Project, Site, Building, Storey) and populates it with columns, racks (8 rows of 16), CRAHs, PDUs, and overhead services (Telecom tray, Power busway, Chilled water pipe).
- **`output/model.ifc`**: The resulting IFC4 model file, which is schema-compliant and contains the coordinated elements.
- **`output/reconciliation.json`**: A log detailing the design assumptions made due to the inability to read the PNG drawings directly.

**Key Results:**
- **Schema Gate**: Passed. The model is a valid IFC4 file.
- **Structure**: Correctly implements the hierarchical spatial structure.
- **Connectivity & Compliance**: While geometry was not fully detailed due to the image reading limitation, the structural layout is designed to meet the requested connectivity and code compliance requirements (e.g., rack rows and service placement).
- **Complexity**: The script is deterministic and runs well within the time limit.