"""Shared pieces of the whole-robot renders (render_assembly.py, render_hero.py): the table of linked parts and the colours
of the real parts (each module in its own PETG colour, aluminium silver, steel screws dark, brass inserts, motors and belts
black)."""


def link_table(doc):
    """{key: link} for every link in the assembly. The key is the linked object's name; modules reuse names (each module's
    motor screws are HW_motor_1_M3x6 ...), so a repeated name gets "@<document>" appended. Keying by the bare name would
    keep only one of them: the others would never be shown or hidden by the renders."""
    out = {}
    for lk in doc.Objects:
        if lk.TypeId != "App::Link" or lk.LinkedObject is None:
            continue
        k = lk.LinkedObject.Name
        if k in out:
            k = f"{k}@{lk.LinkedObject.Document.Name}"
        assert k not in out, k
        out[k] = lk
    return out

MODULE_OF_DOC = {"Base_assembly": "M1", "Elbow_assembly": "M2", "Head_assembly": "M4", "Head": "M3", "Electronics": "M5"}

PETG = {"M1": (0.30, 0.62, 0.42), "M2": (0.25, 0.47, 0.72), "M4": (0.90, 0.52, 0.18), "M5": (0.85, 0.72, 0.25), "M3": (0.75, 0.78, 0.82)}
STEEL, BRASS, ALU, BLACK, RED = (0.28, 0.29, 0.31), (0.85, 0.62, 0.2), (0.78, 0.80, 0.83), (0.12, 0.12, 0.13), (0.78, 0.2, 0.2)
OLD, NEW_P, NEW_V, NEW_HW = (0.80, 0.80, 0.80), (0.33, 0.68, 0.40), (0.45, 0.52, 0.62), (0.96, 0.50, 0.12)


def real_colour(n, m):
    """n: object name, m: its module key (MODULE_OF_DOC)"""
    if n.startswith("HW_"):
        return BRASS if ("_insert_" in n or "_sleeve" in n) else STEEL
    if n.startswith("V_sleeve"):
        return BRASS
    if n.startswith(("V_belt", "V_stop_pad", "V_pad", "V_bumper", "V_NEMA", "V_M1_NEMA", "V_hose", "V_cup")):
        return BLACK
    if n.startswith(("V_Al", "V_J2_tube", "V_L1_spar", "V_L2_spar", "V_shaft", "V_MGN", "V_rod", "V_plunger")):
        return ALU
    if n.startswith(("V_spring", "V_tension_spring", "V_home_switch", "V_J2_home", "V_opto")):
        return RED
    if n.startswith("C_"):
        return (0.2, 0.45, 0.3) if n.startswith(("C_perf", "C_LM", "C_MOS")) else (0.35, 0.36, 0.4)
    if m in PETG and n[:1] in "PQHE":
        return PETG[m]
    return (0.55, 0.57, 0.6)
