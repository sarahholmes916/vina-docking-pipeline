# Vina Docking Pipeline

A small Python workflow for batch ligand preparation and molecular docking with
AutoDock Vina. The pipeline reads ligand `.sdf` files, prepares 3D ligand
structures, converts them to PDBQT, docks each ligand against a prepared
receptor, and writes docking results to an Excel workbook.

## Files

- `vina_docking.py` - Main batch docking pipeline.
- `center_calculation.py` - Helper script for calculating a docking-box center
  from selected residues in a PDB file.
- `LICENSE` - MIT license.

## Requirements

Install these command-line tools and Python packages before running the
pipeline:

- Python 3.9 or newer
- AutoDock Vina, available on your `PATH` as `vina`
- Meeko ligand preparation tools, available on your `PATH` as
  `mk_prepare_ligand.py`
- RDKit
- pandas
- openpyxl

One typical Conda-based setup is:

```bash
conda create -n vina-pipeline -c conda-forge python=3.11 rdkit pandas openpyxl meeko vina
conda activate vina-pipeline
```

## Expected Input Layout

Before running `vina_docking.py`, place your prepared receptor PDBQT file and
ligand SDF files in the expected locations:

```text
vina-docking-pipeline/
+-- vina_docking.py
+-- center_calculation.py
+-- ns1_ed_receptor.pdbqt
+-- split_sdf_files/
    +-- ligand_1.sdf
    +-- ligand_2.sdf
    +-- ligand_3.sdf
```

The pipeline creates these output folders automatically:

```text
split_sdf_files/
+-- prepared_sdf/
+-- prepared_pdbqt/
+-- docked/
```

## Configure the Docking Run

Edit the constants near the top of `vina_docking.py` before running:

```python
DRUGS_DIR = Path("split_sdf_files")
RECEPTOR_PDBQT = Path("ns1_ed_receptor.pdbqt")
RESULTS_XLSX = Path("docking_results.xlsx")

CENTER = (26.448, 12.021, 27.940)
SIZE = (28, 28, 28)

EXHAUSTIVENESS = 8
NUM_MODES = 3

FORCE_REDOCK = False
SAVE_EVERY = 1
```

Important settings:

- `DRUGS_DIR` is the folder containing input `.sdf` ligand files.
- `RECEPTOR_PDBQT` is the prepared receptor file used by Vina.
- `CENTER` and `SIZE` define the Vina search box.
- `EXHAUSTIVENESS` controls docking search thoroughness.
- `NUM_MODES` controls the number of poses Vina reports per ligand.
- `FORCE_REDOCK` controls whether successful previous results are rerun.
- `SAVE_EVERY` controls how often the Excel results file is updated.

## Calculate a Docking Box Center

Use `center_calculation.py` when you want to estimate the search-box center from
specific residues in a receptor PDB file.

Edit these values in `center_calculation.py`:

```python
pdb_path = "/path/to/receptor.pdb"
chain_id = "A"
resis = {84, 85, 86, 87, 88, 89, 134, 135, 136, 137, 138, 140, 141, 142, 143}
```

Then run:

```bash
python center_calculation.py
```

The script prints:

- Number of non-hydrogen atoms used
- `center_x`, `center_y`, and `center_z`
- Residue-coordinate spans along `x`, `y`, and `z`

Copy the printed center values into the `CENTER` tuple in `vina_docking.py`.
Use the span values as a guide when choosing `SIZE`; add enough margin to cover
the binding site.

## Run Docking

From the project root:

```bash
python vina_docking.py
```

For each ligand, the script:

1. Reads the source `.sdf`.
2. Adds explicit hydrogens with RDKit.
3. Generates a 3D conformation if one is missing.
4. Writes a prepared SDF to `split_sdf_files/prepared_sdf/`.
5. Converts the ligand to PDBQT with `mk_prepare_ligand.py`.
6. Runs AutoDock Vina.
7. Saves docked poses to `split_sdf_files/docked/`.
8. Updates `docking_results.xlsx`.

## Outputs

The main result file is:

```text
docking_results.xlsx
```

It contains two sheets:

- `Summary` - One row per molecule, including status, best affinity, input and
  output paths, Vina seed, timestamp, and any error message.
- `Modes` - One row per reported docking mode, including affinity and RMSD
  values.

Docked ligand poses are written as PDBQT files:

```text
split_sdf_files/docked/<molecule>_out.pdbqt
```

## Resume Behavior

The pipeline can resume from an existing `docking_results.xlsx`.

With `FORCE_REDOCK = False`, a ligand is skipped when:

- It already has a `SUCCESS` row in the `Summary` sheet.
- Its source `.sdf` modification time has not changed.

A ligand is rerun when:

- It has no previous result.
- Its previous status was not `SUCCESS`.
- Its source `.sdf` file was modified.
- `FORCE_REDOCK` is set to `True`.

## Troubleshooting

- `Missing receptor PDBQT`: Make sure `RECEPTOR_PDBQT` points to an existing
  prepared receptor file.
- `No .sdf files found`: Put ligand `.sdf` files directly inside
  `split_sdf_files/`.
- `mk_prepare_ligand.py failed`: Confirm Meeko is installed and the command is
  available on your `PATH`.
- `vina failed`: Confirm AutoDock Vina is installed, the receptor/ligand PDBQT
  files are valid, and the docking box is appropriate.
- `RDKit could not read`: Check that the ligand SDF is valid and contains at
  least one readable molecule.

## License

This project is licensed under the MIT License. See `LICENSE` for details.
