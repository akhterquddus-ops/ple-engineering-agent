A complete foundation strategy for the Cattail Run Data Campus (Phase 1) has been developed and packaged into `output/submission.zip`.

### Deliverables Summary

1.  **`foundation_geometry.json`**: Revit-compatible parameter file containing all footing dimensions ($B, L, \text{thickness}$), concrete strength, sulfate exposure, and occupancy details for all 36 foundations.
2.  **`ground_improvement_plan.json`**: Ground improvement programme specifying the number of rigs (based on mobilization constraints), pier diameters (30"), stiffness moduli (per pad), and total linear footage of aggregate piers.
3.  **`foundation_schedule.xlsx`**: Detailed schedule on the owner's template, listing every foundation with its dimensions, reinforcement, concrete, and the decision to use spread footings or improved footings.
4.  **`foundation_feasibility_matrix.md`**: A feasibility and optimization matrix analyzing demand, bearing capacity, settlement, and cost-benefit for each pad and its individual foundations.
5.  **`constraint_register.xlsx`**: A register of applied requirements (bearing capacity, settlement, frost, etc.) citing the governing UFC and project documents.
6.  **`design_basis.md`**: The design basis, starting with the required JSON block, detailing the frost depth (36"), bearing methods, settlement criteria (1.0" limit), and the logic behind the campus-wide ground improvement programme.

**Key Results:**
*   **Frost Depth**: 36 inches (derived from NCEI/AHJ amendment).
*   **Bearing Method**: General bearing capacity equation (UFC 3-220-01).
*   **Settlement Limit**: 1.0 inch total settlement.
*   **Optimization**: Foundations were sized to the minimum width (36") where safe, minimizing costs. Ground improvement was applied where it provided a cost advantage over larger spread footings.
*   **Mobilization**: Rigs were mobilized to serve the improved pads efficiently.