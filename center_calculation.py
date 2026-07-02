import math

pdb_path = "/Users/bholmes75204/Downloads/Drug_Discovery_Research/ns1_ed_2gx9_clean.pdb"
chain_id = "A"
resis = {84,85,86,87,88,89,134,135,136,137,138,140,141,142,143}

coords = []

def is_hydrogen(atom_name, element):
    atom_name = atom_name.strip()
    element = (element or "").strip()
    return element.upper() == "H" or atom_name.startswith("H")

with open(pdb_path, "r") as f:
    for line in f:
        if not (line.startswith("ATOM") or line.startswith("HETATM")):
            continue

        # PDB fixed-width fields
        atom_name = line[12:16]
        chain = line[21:22]
        resi_str = line[22:26].strip()
        element = line[76:78] if len(line) >= 78 else ""

        # Skip if residue number isn't parseable
        try:
            resi = int(resi_str)
        except ValueError:
            continue

        # Filter chain + residues
        if chain != chain_id:
            continue
        if resi not in resis:
            continue

        # Skip hydrogens
        if is_hydrogen(atom_name, element):
            continue

        # Coordinates
        try:
            x = float(line[30:38])
            y = float(line[38:46])
            z = float(line[46:54])
        except ValueError:
            continue

        coords.append((x,y,z))

if not coords:
    raise RuntimeError("No atoms matched. Likely chain ID or residue numbering differs in this file.")

# Centroid
cx = sum(x for x,_,_ in coords) / len(coords)
cy = sum(y for _,y,_ in coords) / len(coords)
cz = sum(z for _,_,z in coords) / len(coords)

# Spans
xs = [x for x,_,_ in coords]
ys = [y for _,y,_ in coords]
zs = [z for _,_,z in coords]
span_x = max(xs) - min(xs)
span_y = max(ys) - min(ys)
span_z = max(zs) - min(zs)

print(f"Atoms used: {len(coords)}")
print(f"center_x = {cx:.3f}")
print(f"center_y = {cy:.3f}")
print(f"center_z = {cz:.3f}")
print(f"span_x = {span_x:.3f} Å")
print(f"span_y = {span_y:.3f} Å")
print(f"span_z = {span_z:.3f} Å")