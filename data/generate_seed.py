import os
import json

def generate_seed_data():
    documents = [
        {
            "doc_id": "MBR-PRD-001",
            "title": "Paracetamol 500mg MBR",
            "module": "Production",
            "submodule": "MBR",
            "version": "v1",
            "status": "Obsolete",
            "effective_date": "2024-01-01",
            "content": """Master Batch Record - Paracetamol 500mg Tablet
Document Number: MBR-PRD-001 | Version: v1 | Status: Obsolete
Effective Date: 2024-01-01 | Department: Production

1. Batch Overview & Recipe Formulation
Product Name: Paracetamol 500mg Tablet. Active Pharmaceutical Ingredient: Paracetamol BP/USP. Target Batch Size: 100 kg. Dosage Form: Oral Solid Dosage (Tablet).
Ingredients list:
- Paracetamol API: 83.33 kg
- Maize Starch (binder): 10.00 kg
- Lactose Monohydrate (diluent): 6.00 kg
- Polyvinylpyrrolidone (PVP K-30): 0.67 kg
Total formulation weight is 100 kg.

2. Step-by-Step Manufacturing Instructions
Step 1: Sifting and Material Verification
Perform line clearance check according to SOP-PRD-031. Ensure previous batch remnants are fully cleared. Inspect sifting room humidity and room temperature.
Verify raw materials against the batch formula. Ensure GRN status is 'Approved'. Pass Paracetamol API and Maize Starch through a 30-mesh vibratory sieve manually.
Critical Process Parameter (CPP): Check sieve mesh integrity visually before and after sifting. Record status. If mesh damage is observed, quarantine material.

Step 2: Dry Mixing and Wet Granulation
Charge the sifted Paracetamol API and Starch into the Rapid Mixer Granulator (RMG-100).
Mix the dry powders for 10 minutes at an impeller speed of 100 RPM with the chopper off.
Prepare the binder solution by dissolving Polyvinylpyrrolidone (PVP K-30) in water.
Slowly add binder solution into the RMG over 5 minutes while running the impeller at 100 RPM and chopper at 1000 RPM.
Knead the wet mass for an additional 2 minutes under the same parameters.
In-Process Control (IPC): Perform wet mass visual verification and measure Loss on Drying (LOD). The LOD must be NMT 3.0%.

Step 3: Drying and Milling
Transfer wet granules to the Tray Dryer. Dry the wet mass at a temperature of 50°C (CPP limit: 50°C ± 5°C).
Monitor product temperature. Dry until the final moisture content is within specification.
IPC: Sample granules after 120 minutes of drying. Test LOD at 105°C using moisture analyzer. The LOD must be NMT 2.0%."""
        },
        {
            "doc_id": "MBR-PRD-001",
            "title": "Paracetamol 500mg MBR",
            "module": "Production",
            "submodule": "MBR",
            "version": "v2",
            "status": "Approved",
            "effective_date": "2025-06-01",
            "content": """Master Batch Record - Paracetamol 500mg Tablet
Document Number: MBR-PRD-001 | Version: v2 | Status: Approved
Effective Date: 2025-06-01 | Department: Production

1. Batch Overview & Recipe Formulation
Product Name: Paracetamol 500mg Tablet. Active Pharmaceutical Ingredient: Paracetamol BP/USP. Target Batch Size: 100 kg. Dosage Form: Oral Solid Dosage (Tablet).
Ingredients list:
- Paracetamol API: 83.33 kg (83.33% w/w)
- Microcrystalline Cellulose (MCC) pH 102: 10.00 kg (10.00% w/w)
- Maize Starch (binder): 5.00 kg (5.00% w/w)
- Polyvinylpyrrolidone (PVP K-30): 1.00 kg (1.00% w/w)
- Magnesium Stearate (lubricant): 0.67 kg (0.67% w/w)
Total formulation weight is 100 kg.

2. Step-by-Step Manufacturing Instructions
Step 1: Sifting and Material Verification
Perform line clearance check according to SOP-PRD-031. Ensure previous batch remnants are fully cleared. Inspect sifting room humidity (limits: NMT 45% RH) and room temperature (limits: 22°C ± 2°C).
Verify raw materials against the batch formula. Ensure GRN status is 'Approved'. Pass Paracetamol API and Microcrystalline Cellulose (MCC) through a 40-mesh vibratory sieve (Sieve ID: SV-04).
Critical Process Parameter (CPP): Check sieve mesh integrity visually and physically before and after sifting. Record status as 'Intact'. If mesh damage is observed, quarantine material immediately and raise a deviation report.

Step 2: Dry Mixing and Wet Granulation
Charge the sifted Paracetamol API and MCC into the Rapid Mixer Granulator (RMG-100).
Mix the dry powders for 10 minutes at an impeller speed of 100 RPM with the chopper off.
Prepare the binder solution by dissolving Polyvinylpyrrolidone (PVP K-30) in purified water (ratio 1:5) at 60°C.
Slowly add binder solution into the RMG over 3 minutes while running the impeller at 150 RPM (CPP limit: 150 RPM ± 10) and chopper at 1500 RPM (CPP limit: 1500 RPM ± 50).
Knead the wet mass for an additional 2 minutes under the same parameters to achieve optimal granules endpoint.
In-Process Control (IPC): Perform wet mass visual verification and measure Loss on Drying (LOD). The LOD must be NMT 2.0% (target 1.8%).

Step 3: Drying and Milling
Transfer wet granules to the Fluid Bed Dryer (FBD-02) bowl. Dry the wet mass at an inlet air temperature of 60°C (CPP limit: 60°C ± 5°C).
Monitor exhaust air temperature (NMT 45°C) and product temperature. Dry until the final moisture content is within specification.
IPC: Sample granules after 30 minutes of drying. Test LOD at 105°C using moisture analyzer. The LOD must be NMT 1.5%.
Mill the dried granules using a multi-mill equipped with a 1.5 mm screen at medium speed."""
        },
        {
            "doc_id": "MBR-PRD-002",
            "title": "Amoxicillin 250mg MBR",
            "module": "Production",
            "submodule": "MBR",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2025-01-15",
            "content": """Master Batch Record - Amoxicillin 250mg Capsule
Document Number: MBR-PRD-002 | Version: v1 | Status: Approved
Effective Date: 2025-01-15 | Department: Production

1. Batch Overview & Recipe Formulation
Product Name: Amoxicillin 250mg Capsule. Active Pharmaceutical Ingredient: Amoxicillin Trihydrate. Target Batch Size: 80 kg. Dosage Form: Oral Solid Dosage (Hard Gelatin Capsule).
Ingredients list:
- Amoxicillin Trihydrate API: 65.00 kg
- Lactose Monohydrate (diluent): 14.20 kg
- Magnesium Stearate (lubricant): 0.80 kg
Total formulation weight is 80 kg.

2. Step-by-Step Manufacturing Instructions
Step 1: Blending and Material Issue
Perform line clearance check. Sift the Amoxicillin Trihydrate and Lactose Monohydrate through a 30-mesh sieve (Sieve ID: SV-02).
Load the sifted Amoxicillin Trihydrate and Magnesium Stearate into a double cone blender (Blender ID: BL-05).
Blend for 20 minutes at a rotation speed of 18 RPM.
Critical Process Parameter (CPP): Blender speed must be maintained at 18 RPM ± 2 RPM. Blending time must be 20 minutes ± 1 minute.
In-Process Control (IPC): Sample the blend from 10 different locations. Perform Blend Uniformity Assay (acceptance limits: 98.0% to 102.0% with RSD NMT 5.0%).

Step 2: Capsule Filling
Clean and set up the automatic capsule filling machine (AFM-01) with Size 1 capsule capsules.
Load empty capsule shells into the hopper. Set machine parameters for filling speed and compaction force.
Run the automatic capsule filling machine at a target speed of 400 capsules per minute (CPP limit: 400 cpm ± 50 cpm).
IPC: Check average weight of filled capsules. Take a sample of 20 capsules every 30 minutes and weigh. Acceptance criteria: average weight 350mg ± 5% (limits: 332.5mg to 367.5mg). Perform lock length verification and visual inspection for defects."""
        },
        {
            "doc_id": "BMR-PRD-BATCH-220",
            "title": "Paracetamol Batch 220 BMR",
            "module": "Production",
            "submodule": "BMR",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-03-01",
            "content": """Batch Manufacturing Record (BMR) - Paracetamol 500mg Tablet
Batch Number: BATCH-220 | MBR Reference: MBR-PRD-001 v2
Manufacturing Date: 2026-03-01 | Facility: Solid Orals Block, Line 3

1. Batch Identification & Execution Summary
This document records the actual batch execution details for the manufacture of Paracetamol 500mg Tablets, Batch No: BATCH-220. The target yield is 200,000 tablets (100 kg).

2. Execution Log of Process Stages
Stage 1: Raw Material Dispensing and Sifting
- Dispensing: All materials were dispensed from quarantine to warehouse stock after verifying GRN-2026-045.
- Sifting: Executed Step 1 on 2026-03-01 at 09:30 AM by Operator John Doe. Sifted Paracetamol API and MCC through a 40-mesh sieve (Sieve ID: SV-04).
- Critical Parameter Check: Sieve mesh integrity was checked visually and physically before sifting and after completion. Sieve status: INTACT. Verified by QA Inspector.

Stage 2: Dry Mixing and Wet Granulation
- Dry Mixing: Charged Paracetamol API and MCC into Rapid Mixer Granulator (RMG-100). Dry mixed for 10 minutes at 100 RPM.
- Wet Granulation: Prepared binder solution of PVP K-30 in purified water. Added binder solution over 3 minutes.
- Impeller Speed: Maintained at 152 RPM (within limit 150 RPM ± 10).
- Chopper Speed: Maintained at 1510 RPM (within limit 1500 RPM ± 50).
- Kneading: Kneaded mass for 2 minutes.
- IPC Check: Wet mass endpoint achieved. Loss on Drying (LOD) achieved was 1.8% (within limit NMT 2.0%). Verified by Operator.

Stage 3: Drying and Milling
- Drying: Loaded wet granules into Fluid Bed Dryer (FBD-02). Dried granules at an inlet air temperature of 59°C (within limit 60°C ± 5°C).
- IPC Check: Drying process completed in 35 minutes. Sample tested for final moisture content. Final dried granules LOD was 1.2% (within limit NMT 1.5%). Verified by supervisor."""
        },
        {
            "doc_id": "BMR-PRD-BATCH-221",
            "title": "Amoxicillin Batch 221 BMR",
            "module": "Production",
            "submodule": "BMR",
            "version": "v1",
            "status": "Draft",
            "effective_date": "2026-06-01",
            "content": """Batch Manufacturing Record (BMR) - Amoxicillin 250mg Capsule
Batch Number: BATCH-221 | MBR Reference: MBR-PRD-002 v1
Manufacturing Date: 2026-06-01 | Current Status: Executing Blending (DRAFT)

1. Batch Identification & Execution Summary
This BMR records the ongoing manufacturing logs for Amoxicillin 250mg Capsules, Batch No: BATCH-221. The target yield is 228,000 capsules (80 kg).

2. Execution Log of Process Stages
Stage 1: Raw Material Verification and Dispensing
- Material Dispensing: Active pharmaceutical ingredient Amoxicillin Trihydrate (Lot: GRN-2026-047, status: Draft) was dispensed. Lactose Monohydrate and Magnesium Stearate were verified against batch requirements.
- Sifting: Operator sifted materials through a 30-mesh sieve (SV-02). Verified sieve status: INTACT.

Stage 2: Lubrication and Blending
- Charging: Loaded Amoxicillin Trihydrate and Magnesium Stearate into double cone blender (BL-05).
- Blending Speed: Set blender speed to 18 RPM. Timer set to 20 minutes.
- Blender Execution: Blender run completed. Record shows rotation speed was stable at 18 RPM.
- IPC Check: Sampled blend from 10 locations. Blend uniformity assay result was 99.5% with RSD 3.2% (within limits: 98.0%-102.0%, RSD NMT 5.0%). Verified by QA Analyst.

Stage 3: Capsule Filling
- AFM-01 Setup: Capsule filling machine AFM-01 cleanup in progress. Machine setup parameters undergoing line clearance checks.
- Capsule Filling Process: Not started."""
        },
        {
            "doc_id": "SOP-PRD-014",
            "title": "Granulator Setup SOP",
            "module": "Production",
            "submodule": "SOP",
            "version": "v1",
            "status": "Obsolete",
            "effective_date": "2023-05-01",
            "content": """Standard Operating Procedure for Granulator Setup and Cleaning
Document Number: SOP-PRD-014 | Version: v1 | Status: Obsolete
Effective Date: 2023-05-01 | Department: Production

1. Objective & Scope
This SOP describes the setup and cleaning operations for the old Rapid Mixer Granulator. It applies to all operators in the oral solid dosage block.

2. Assembly and Setup Instructions
- Mount the main impeller onto the central drive shaft first. Ensure it seats correctly.
- Mount the chopper assembly next.
- Tighten both the impeller and chopper locknuts using a standard hand wrench until tight.
- Verify that the electrical power source is connected. Turn on the main isolator.
- Run the empty machine for 1 minute to check for abnormal noise or vibration. Record results in the equipment logbook.

3. Cleaning Instructions
- Shutdown and isolate the machine. Post a 'Cleaning in Progress' sign.
- Clean the granulator bowl using cold tap water. Use a scrubbing brush to remove sticky residue.
- Wash the chopper blade and impeller with cold water.
- Wipe down the exterior surfaces of the machine with a damp cloth.
- Dry the bowl and contact parts with a lint-free cloth. Perform visual inspection for cleanliness."""
        },
        {
            "doc_id": "SOP-PRD-014",
            "title": "Granulator Setup SOP",
            "module": "Production",
            "submodule": "SOP",
            "version": "v2",
            "status": "Approved",
            "effective_date": "2025-08-10",
            "content": """Standard Operating Procedure for Rapid Mixer Granulator (RMG) Setup and Cleaning
Document Number: SOP-PRD-014 | Version: v2 | Status: Approved
Effective Date: 2025-08-10 | Department: Production

1. Purpose and Scope
This procedure details the step-by-step setup, verification, and cleaning protocols for the Rapid Mixer Granulator (RMG-100) to ensure compliance with cGMP standards and prevent product contamination.

2. Assembly and Setup Procedure
- Line Clearance Check: Before setup, verify that the RMG room is clean and has a signed 'Line Clearance' tag from the QA inspector (as per SOP-PRD-031).
- Mounting the Impeller: Install the main impeller onto the drive shaft. Ensure the locking pin is fully engaged.
- Mounting the Chopper: Slide the chopper blade onto the chopper shaft.
- Torque Application: Torque both the impeller locknut and the chopper nut to exactly 45 Nm using a calibrated torque wrench. Record the torque value in the batch record.
- Safety Switch Verification: Inspect the lid limit switch and the discharge valve limit switch to verify functionality. If safety switches are bypassed, do not operate the machine.
- Integrity Test: Secure the lid. Run the empty machine for 2 minutes at 50 RPM to check mechanical integrity and verify that there is no friction or scraping noise.

3. Cleaning Procedure (A-type Cleaning)
- Isolate the electrical power supply and perform Lockout/Tagout (LOTO).
- Wash the bowl, impeller, and chopper with a 2% Teepol detergent solution in hot purified water.
- Rinse all contact parts thoroughly with hot purified water until no foam is present.
- Dry contact parts using clean, dry compressed air.
- Perform QA Swab Test: Rub the swab across the discharge port, chopper shaft, and impeller blades. Analyze the swab for detergent residues and active ingredients."""
        },
        {
            "doc_id": "SOP-PRD-020",
            "title": "Compression Operation SOP",
            "module": "Production",
            "submodule": "SOP",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2025-09-01",
            "content": """Standard Operating Procedure for Tablet Compression Machine Operation
Document Number: SOP-PRD-020 | Version: v1 | Status: Approved
Effective Date: 2025-09-01 | Department: Production

1. Purpose and Scope
This document defines the instructions for operating the rotary tablet compression machine (CP-45) to ensure consistent tablet quality parameters (weight, thickness, and hardness).

2. Pre-operation Setup
- Verify that the compression room has undergone Line Clearance and is clean.
- Ensure the upper and lower punches, along with the dies, are installed correctly. Use calibrated tools.
- Set initial fill depth controls to match the target tablet weight of 500mg.
- Fill the hopper with the approved, lubricated blend.
- Start the machine in jog mode (manual rotation) to collect initial sample tablets. Check tablet weight, thickness, and hardness. Adjust compression rollers if necessary.

3. Routine Operation & In-Process Checks
Once parameters are locked, switch to automatic run mode. Perform the following checks:
- Weight Variation Test: Collect 10 tablets every 30 minutes. Weigh them together and calculate the average. Individual weight must be within 500mg ± 5% (limits: 475mg to 525mg).
- Hardness Test: Test the hardness of 5 tablets every 60 minutes using the digital hardness tester. The acceptable hardness limit is 8 to 12 kp.
- Thickness Test: Measure thickness of 5 tablets using a vernier caliper. Limits: 4.5mm ± 0.2mm.
- Friability Test: Measure friability of 10 tablets every 2 hours using the friabilator. The friability must be NMT 0.8% weight loss."""
        },
        {
            "doc_id": "SOP-PRD-031",
            "title": "Line Clearance SOP",
            "module": "Production",
            "submodule": "SOP",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2025-10-01",
            "content": """Standard Operating Procedure for Production Line Clearance
Document Number: SOP-PRD-031 | Version: v1 | Status: Approved
Effective Date: 2025-10-01 | Department: Quality Assurance / Production

1. Purpose
This procedure defines the line clearance protocols to be performed before starting any manufacturing operation (dispensing, sifting, granulation, blending, compression, or packaging) to prevent product mix-ups, cross-contamination, and labeling errors.

2. Procedure
- Clearance Process: Remove all materials, labels, batch records (BMRs), and containers from the previous batch.
- Cleaning Check: Verify that the equipment and room have been cleaned according to the relevant SOP. Contact parts must be visually clean with a signed 'Cleaned' tag.
- Environment Check: Measure and record the ambient temperature (limit: 22°C ± 2°C) and relative humidity. Ensure relative humidity is below 45% for effervescent tablets.
- Final Inspection: A QA inspector must walk through the room and perform a visual check.
- Authorization: The QA inspector will sign the 'Line Clearance Checklist' and hand over the room. No manufacturing stage can start without an approved line clearance tag."""
        },
        {
            "doc_id": "SOP-PRD-005",
            "title": "Blender Operation SOP",
            "module": "Production",
            "submodule": "SOP",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2025-03-01",
            "content": """Standard Operating Procedure for Double Cone Blender Operation
Document Number: SOP-PRD-005 | Version: v1 | Status: Approved
Effective Date: 2025-03-01 | Department: Production

1. Purpose and Scope
This procedure describes the operating and safety instructions for the double cone blender (BL-05) to ensure uniform blending of pharmaceutical powder recipes.

2. Blender Operation Steps
- Line Clearance: Verify the sifting and granulating stages are complete and the area has been cleared.
- Loading: Load the dry granules and active ingredients into the blender through the charging port. Do not exceed the maximum fill level.
- Sealing: Close the charging port lid. Secure and tighten all locking clamps.
- Parameters: Set the rotation speed control to exactly 18 RPM. Set the timer to 20 minutes.
- Blending: Turn the main switch to 'ON'. Ensure the safety cage is closed. Start the blender.
- Unloading: Allow the blender to stop. Open safety cage, rotate blender manually to the discharge position, and discharge granules into clean containers.

3. Safety Precautions
- Ensure the safety cage is closed before starting the blender. The limit switch will prevent rotation if the cage is open.
- Never bypass the safety cage limit switch. Do not attempt to open the cage while the blender is rotating."""
        },
        {
            "doc_id": "DEV-2026-001",
            "title": "Hardness OOS Deviation",
            "module": "Quality",
            "submodule": "Deviation",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-04-10",
            "content": """Deviation Report: DEV-2026-001
Title: Out of Specification (OOS) for Tablet Hardness | Classification: Major
Occurred Date: 2026-04-10 | Status: Closed | Department: Quality Assurance

1. Description of Event
During the compression of Paracetamol Batch 218 on 2026-04-10, the in-process quality control tests showed that the average tablet hardness dropped to 6.2 kp. This is out of specification (OOS), as the tablet compression SOP-PRD-020 mandates a hardness limit of 8.0 to 12.0 kp.

2. Investigation and Root Cause Analysis
An investigation was initiated by the Production team. A review of the machine parameters revealed that the operator had increased the tablet compression speed from 20 rpm to 30 rpm to speed up production. However, they did not increase the compaction force accordingly.
Root Cause: The elevated machine speed resulted in insufficient dwell time (the duration the punch exerts pressure on the powder mix), leading to weak tablet bonding and lower hardness values.

3. Impact Assessment and Immediate Containment Action
The tablets produced during the high-speed run showed an elevated friability of 1.4% (limit: NMT 0.8%), meaning they would chip during packaging. All affected tablets (approx. 50 kg) were immediately quarantined. The compression machine was stopped, and the speed was set back to 20 rpm. The batch is currently held under quarantine for sorting or disposal."""
        },
        {
            "doc_id": "DEV-2026-002",
            "title": "Blend Uniformity Failure",
            "module": "Quality",
            "submodule": "Deviation",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-05-02",
            "content": """Deviation Report: DEV-2026-002
Title: Blend Uniformity Failure for Amoxicillin Batch 219 | Classification: Critical
Occurred Date: 2026-05-02 | Status: Closed | Department: Quality Assurance

1. Description of Event
During quality control testing of Amoxicillin Batch 219 blend on 2026-05-02, the blend uniformity assay results showed a Relative Standard Deviation (RSD) of 7.2%. This exceeds the acceptable in-process control limit of RSD NMT 5.0% specified in MBR-PRD-002.

2. Investigation and Root Cause Analysis
A QA investigation was conducted in the blending area. The logbooks showed that the operator loaded 88 kg of material into the double cone blender (BL-05) instead of the validated batch size of 80 kg. This represents 110% of the blender's working volume.
Root Cause: The overloading of the blender restricted particle movement and did not leave enough head-space for convection and shear blending. As a result, the active ingredient Amoxicillin API did not distribute uniformly.

3. Impact and Corrective Action
Because blend uniformity is critical for capsule dose consistency, the batch could not proceed to capsule filling. The entire 88 kg batch was rejected and sent to the waste disposal facility. A deviation link was established to create CAPA-2026-002."""
        },
        {
            "doc_id": "DEV-2026-003",
            "title": "Temperature Excursion",
            "module": "Quality",
            "submodule": "Deviation",
            "version": "v1",
            "status": "Draft",
            "effective_date": "2026-06-05",
            "content": """Deviation Report: DEV-2026-003
Title: Temperature Excursion in Fluid Bed Dryer | Classification: Major (DRAFT)
Occurred Date: 2026-06-05 | Status: Under Investigation | Department: Quality

1. Description of Event
During the drying stage of Paracetamol Batch 222 in FBD-02 on 2026-06-05, the inlet air temperature rose to 72°C. This exceeds the approved MBR limit of 60°C ± 5°C (acceptable range: 55°C to 65°C) for a duration of 15 minutes.

2. Investigation & Root Cause Analysis
The operator noticed the temperature alarm and manually shut down the steam heating valve. An engineering technician inspected the system and discovered that the temperature controller sensor was faulty. It was transmitting a reading that was 15°C lower than the actual temperature.
Root Cause: Sensor failure caused the automatic control loop to keep the steam valve fully open.

3. Impact Assessment (Ongoing)
Paracetamol API is known to be heat-sensitive at elevated temperatures over prolonged periods. Samples have been sent to the QC laboratory for assay verification and degradation impurities analysis. The batch is currently quarantined."""
        },
        {
            "doc_id": "CAPA-2026-001",
            "title": "CAPA for Hardness OOS",
            "module": "Quality",
            "submodule": "CAPA",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-04-20",
            "content": """Corrective and Preventive Action (CAPA) Report: CAPA-2026-001
Title: CAPA for Tablet Hardness OOS | Related Deviation: DEV-2026-001
Effective Date: 2026-04-20 | Status: Implemented | Department: Quality Assurance

1. Root Cause Summary
The root cause for the hardness OOS in DEV-2026-001 was determined to be an unauthorized increase in tablet compression machine speed from 20 rpm to 30 rpm. This reduced the compression dwell time, leading to poor tablet binding.

2. Action Plan and Implementation Logs
The CAPA plan was approved on 2026-04-15 with the following actions:
- Action 1: Lock compression machine speed controls. Install a password protection system on the CP-45 control panel to restrict speed parameters above 20 rpm unless authorized by a supervisor.
- Action 2: Revise the Tablet Compression SOP-PRD-020. Update the document to explicitly state the maximum speed limits (20 rpm) and specify the corresponding compaction force limits.
- Action 3: Conduct operator training. Train all compression technicians on the physical impact of compression speed on dwell time, compaction force, and tablet hardness. Keep training logs.

3. Verification
Verification checks confirm that the password lock has been installed, SOP-PRD-020 has been updated, and training records for 12 operators have been signed off. CAPA is closed."""
        },
        {
            "doc_id": "CAPA-2026-002",
            "title": "CAPA for Blend Failure",
            "module": "Quality",
            "submodule": "CAPA",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-05-15",
            "content": """Corrective and Preventive Action (CAPA) Report: CAPA-2026-002
Title: CAPA for Blend Uniformity Failure | Related Deviation: DEV-2026-002
Effective Date: 2026-05-15 | Status: Open | Department: Quality Assurance

1. Root Cause Summary
The root cause for the blend uniformity failure in DEV-2026-002 was the overloading of the double cone blender (BL-05) to 88 kg (110% of validated working capacity), which restricted convective powder mixing.

2. Action Plan and Tasks
The following CAPA tasks are scheduled to prevent recurrence:
- Task 1: Revise MBR-PRD-002 for Amoxicillin. Update the recipe to restrict the maximum double cone blender charge weight to 80 kg (which represents 80% of the blender's working volume).
- Task 2: Install Blender Level Sensor. Place an automatic load-cell based weight verification and proximity sensor in the blender bowl to disable rotation if the loading exceeds 80 kg.
- Task 3: Update Blender SOP-PRD-005. Add a mandatory step in the SOP requiring the operator to verify and record the loading weight in the batch record, verified by a supervisor.

3. Due Date
The target due date for completing all tasks is 2026-07-30. Implementation status is monitored weekly by QA."""
        },
        {
            "doc_id": "GRN-2026-045",
            "title": "API Paracetamol Incoming",
            "module": "Inventory",
            "submodule": "GRN",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-03-10",
            "content": """Goods Receipt Note (GRN): GRN-2026-045
Material Name: Paracetamol API | Material Code: M-101 | Received Qty: 500 kg
Received Date: 2026-03-10 | Status: Approved | Vendor: Mallinckrodt Chemical

1. Incoming Materials Inspection
The shipment of 500 kg of Paracetamol API was received in 20 fiber drums of 25 kg each. The warehouse technician verified that all container seals were intact and labels matched the purchase order.

2. QC Testing and Certificate of Analysis (CoA)
A composite sample was drawn by the QC department and tested according to USP standards:
- Physical Appearance: White, odorless crystalline powder. (Conforms)
- Assay value: 99.8% (Specification: 98.0% to 101.0% on dried basis).
- Loss on Drying: 0.15% (Specification: NMT 0.5%).
- Heavy Metals: Less than 10 ppm. (Conforms)
The CoA was checked, verified, and signed off by the Quality Control laboratory.

3. Quality Status & Storage
Based on the analytical results, the material is approved for production. The containers have been tagged with 'Approved' labels and released to Warehouse Room A (Controlled Temperature: 20°C - 25°C). Lot number is GRN-2026-045."""
        },
        {
            "doc_id": "GRN-2026-046",
            "title": "Excipient MCC Incoming",
            "module": "Inventory",
            "submodule": "GRN",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-03-12",
            "content": """Goods Receipt Note (GRN): GRN-2026-046
Material Name: Microcrystalline Cellulose (MCC) pH 102 | Material Code: M-203
Received Qty: 1000 kg | Received Date: 2026-03-12 | Status: Approved

1. Shipment Verification
Received 40 bags of 25 kg each of Microcrystalline Cellulose pH 102 from supplier FMC Biopolymer. Drums and packaging were inspected for leakage. All packaging is intact.

2. Quality Control Results
The QC department sampled and evaluated the excipient material:
- Loss on Drying: Tested at 105°C for 3 hours. Result is 4.1% (Specification: NMT 5.0%).
- Particle Size Distribution: Checked via sieve analysis. Conforms to pH 102 grade.
- Heavy Metals: Less than 10 ppm. (Conforms)
- Microbial Limits: Total aerobic microbial count is 50 cfu/g (limit: NMT 1000 cfu/g).
The COA has been verified against raw material specifications.

3. Release Details
The material is approved for manufacturing. It is stored in Warehouse Room B. Lot number is GRN-2026-046."""
        },
        {
            "doc_id": "GRN-2026-047",
            "title": "API Amoxicillin Incoming",
            "module": "Inventory",
            "submodule": "GRN",
            "version": "v1",
            "status": "Draft",
            "effective_date": "2026-06-08",
            "content": """Goods Receipt Note (GRN): GRN-2026-047
Material Name: Amoxicillin Trihydrate API | Material Code: M-102 | Received Qty: 300 kg
Received Date: 2026-06-08 | Status: Under Testing (DRAFT) | Supplier: DSM Sinochem

1. Shipment Verification
Received 12 drums of 25 kg each of Amoxicillin Trihydrate API. Containers were transferred to the quarantine area for sampling.

2. QC Analysis (In Progress)
Samples were drawn on 2026-06-09:
- Chemical Assay: Initial HPLC assay result is 98.5% (Specification: 97.5% to 102.0%).
- Loss on Drying: 12.8% (Specification: 11.5% to 14.5%).
- Microbiology Testing: Awaiting results for sterility, endotoxins, and total bioburden. The incubation period for sterility is 7 days.

3. Warehouse Status
The material is currently held under Quarantine status in the Warehouse quarantine room. Drums are tagged with yellow 'Quarantine' labels. Release pending QC release authorization."""
        },
        {
            "doc_id": "STK-2026-011",
            "title": "API Issue to Production",
            "module": "Inventory",
            "submodule": "StockMove",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-03-15",
            "content": """Stock Movement Record: STK-2026-011
Transaction Type: Issue to Production | Date: 2026-03-15 | Status: Approved
From Location: Warehouse Room A | To Location: Production Dispensing Area

1. Transaction Overview
This record documents the physical transfer and issue of active pharmaceutical ingredients from the warehouse inventory to the production dispensing area for batch execution.

2. Material Issue Logs
- Material: Paracetamol API
- Material Code: M-101
- Quantity Issued: 100 kg (4 drums of 25 kg each)
- Batch Reference: Issued for Paracetamol Batch 220 (BMR: BMR-PRD-BATCH-220)
- Lot Number: GRN-2026-045 (Supplier Lot: MAL-PAR-9921)
- Authorized by: Warehouse Manager, John Smith

3. Quality Check
Before dispatching the material, the warehouse technician verified that the containers were tagged with green 'Approved' labels, and the lot number matched the BMR issue request. Temperature log of warehouse: 22.4°C. Cleanliness check of transport pallets was completed."""
        },
        {
            "doc_id": "STK-2026-012",
            "title": "Finished Goods Dispatch",
            "module": "Inventory",
            "submodule": "StockMove",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-04-05",
            "content": """Stock Movement Record: STK-2026-012
Transaction Type: Finished Goods Dispatch | Date: 2026-04-05 | Status: Approved
From Location: Finished Goods Warehouse | To Location: Distributor (PharmaCare Ltd)

1. Transaction Overview
This stock movement record covers the dispatch of finished pharmaceutical products from the warehouse inventory to the external distributor.

2. Dispatch Logs
- Material: Paracetamol 500mg Tablets
- Quantity Dispatched: 180,000 tablets (equivalent to 18 boxes of 10,000 tablets each)
- Batch Reference: Batch BATCH-218 (manufactured under MBR-PRD-001 v2)
- Shipment Temperature: Maintained at 22°C (monitored via USB data logger)
- Bill of Lading / Invoice Ref: INV-2026-9912
- Authorized by: Logistics Supervisor, Robert Green

3. Verification
The dispatch supervisor verified the batch number and expiry date on each shipper carton. Visual inspection of the transport truck was performed to ensure clean conditions and functioning temperature controls before loading."""
        },
        {
            "doc_id": "STK-2026-013",
            "title": "Rejected Material Return",
            "module": "Inventory",
            "submodule": "StockMove",
            "version": "v1",
            "status": "Approved",
            "effective_date": "2026-05-20",
            "content": """Stock Movement Record: STK-2026-013
Transaction Type: Rejected Material Return | Date: 2026-05-20 | Status: Approved
From Location: Quarantine Area | To Location: Waste Disposal Facility

1. Transaction Overview
This record documents the stock movement and transfer of rejected/non-conforming materials from the quarantine storage area to the dedicated waste disposal facility for secure destruction.

2. Material Details
- Material: Amoxicillin Blend
- Quantity Transferred: 80 kg (blend powder in double-lined drums)
- Batch Reference: Amoxicillin Batch BATCH-219 (rejected under deviation DEV-2026-002)
- Destination: Solid Waste Incineration Unit (Zone 4)
- Disposal Reference: DS-2026-0142
- Authorized by: Quality Assurance Director, Emily Davis

3. Execution Notes
The transfer was performed under direct supervision of the QA inspector. The drums were locked, tagged with red 'Rejected for Destruction' labels, and transported to the incineration unit. A certificate of destruction will be attached to this record."""
        }
    ]
    
    data_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(data_dir, exist_ok=True)
    
    file_path = os.path.join(data_dir, "seed_documents.json")
    with open(file_path, "w") as f:
        json.dump(documents, f, indent=2)
        
    print(f"Generated {len(documents)} simulated documents at {file_path}")

if __name__ == "__main__":
    generate_seed_data()
