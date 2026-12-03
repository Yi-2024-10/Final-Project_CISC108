"""
Chemical Stiochiometry & Reaction Assistant
-------------------------------------------------------------------------------------
Advanced Coding Techniques Used (Beyond CISC 108 Scope):
1. Dictionaries & '.get()' (in "ATOMIC_MASSES" & "parse_atom_counts"):
   - Maps element symbols to atomic masses and counts atoms per element in O(1) time.
2. Stack-Based Parentheses Parsing (in "parse_atom_counts"):
   - Uses a list of dictionaries as a stack ('append' & 'pop') to multiply
     grouped polyatomic ions like Ca(OH)2 by their subscripts.
3. Arbitrary Keyword Arguments ('**kwargs' in "mass_save"):
   - Collects dynamically generated 'TextBox' fields into a
     dictionary to handle equations with a variable number of substances.
"""
from dataclasses import dataclass, field
from drafter import *

# Global constant dictionary mapping all 118 periodic table elements to standard atomic masses (g/mol)
ATOMIC_MASSES = {
    "H": 1.008, "He": 4.0026,
    "Li": 6.94, "Be": 9.0122, "B": 10.81, "C": 12.011, "N": 14.007, "O": 15.999, "F": 18.998, "Ne": 20.180,
    "Na": 22.990, "Mg": 24.305, "Al": 26.982, "Si": 28.085, "P": 30.974, "S": 32.06, "Cl": 35.45, "Ar": 39.948,
    "K": 39.098, "Ca": 40.078, "Sc": 44.956, "Ti": 47.867, "V": 50.942, "Cr": 51.996, "Mn": 54.938, "Fe": 55.845,
    "Co": 58.933, "Ni": 58.693, "Cu": 63.546, "Zn": 65.38, "Ga": 69.723, "Ge": 72.630, "As": 74.922, "Se": 78.971,
    "Br": 79.904, "Kr": 83.798,
    "Rb": 85.468, "Sr": 87.62, "Y": 88.906, "Zr": 91.224, "Nb": 92.906, "Mo": 95.95, "Tc": 98.0, "Ru": 101.07,
    "Rh": 102.91, "Pd": 106.42, "Ag": 107.87, "Cd": 112.41, "In": 114.82, "Sn": 118.71, "Sb": 121.76, "Te": 127.60,
    "I": 126.90, "Xe": 131.29,
    "Cs": 132.91, "Ba": 137.33,
    "La": 138.91, "Ce": 140.12, "Pr": 140.91, "Nd": 144.24, "Pm": 145.0, "Sm": 150.36, "Eu": 151.96, "Gd": 157.25,
    "Tb": 158.93, "Dy": 162.50, "Ho": 164.93, "Er": 167.26, "Tm": 168.93, "Yb": 173.05, "Lu": 174.97,
    "Hf": 178.49, "Ta": 180.95, "W": 183.84, "Re": 186.21, "Os": 190.23, "Ir": 192.22, "Pt": 195.08, "Au": 196.97,
    "Hg": 200.59, "Tl": 204.38, "Pb": 207.2, "Bi": 208.98, "Po": 209.0, "At": 210.0, "Rn": 222.0,
    "Fr": 223.0, "Ra": 226.0,
    "Ac": 227.0, "Th": 232.04, "Pa": 231.04, "U": 238.03, "Np": 237.0, "Pu": 244.0, "Am": 243.0, "Cm": 247.0,
    "Bk": 247.0, "Cf": 251.0, "Es": 252.0, "Fm": 257.0, "Md": 258.0, "No": 259.0, "Lr": 266.0,
    "Rf": 267.0, "Db": 268.0, "Sg": 269.0, "Bh": 270.0, "Hs": 277.0, "Mt": 278.0, "Ds": 281.0, "Rg": 282.0,
    "Cn": 285.0, "Nh": 286.0, "Fl": 289.0, "Mc": 290.0, "Lv": 293.0, "Ts": 294.0, "Og": 294.0
}


def split_coeff_and_formula(term: str):
    """Separate the leading stoichiometric coefficient from the chemical formula (e.g., '2H2O' -> (2, 'H2O'))."""
    term = term.strip()
    i = 0
    while i < len(term) and term[i].isdigit():
        i += 1
    if i > 0:
        return int(term[:i]), term[i:].strip()
    return 1, term


def parse_atom_counts(formula: str) -> dict[str, int]:
    """Parse a chemical formula into a dictionary of element counts (supports parentheses, e.g., Ca(OH)2 -> {'Ca': 1, 'O': 2, 'H': 2}).
    
    Uses a list of dictionaries as a stack to handle nested or grouped parentheses:
    pushes a new empty dict on '(', and pops, multiplies atom counts by the subscript, and merges into the outer dict on ')'.
    """
    stack: list[dict[str, int]] = [{}]
    i = 0
    n = len(formula)
    while i < n:
        ch = formula[i]
        if ch == "(":
            stack.append({})
            i += 1
        elif ch == ")":
            i += 1
            num_str = ""
            while i < n and formula[i].isdigit():
                num_str += formula[i]
                i += 1
            mult = int(num_str) if num_str else 1
            group_counts = stack.pop()
            for elem, cnt in group_counts.items():
                stack[-1][elem] = stack[-1].get(elem, 0) + cnt * mult
        elif ch.isupper():
            elem = ch
            i += 1
            if i < n and formula[i].islower():
                elem += formula[i]
                i += 1
            num_str = ""
            while i < n and formula[i].isdigit():
                num_str += formula[i]
                i += 1
            count = int(num_str) if num_str else 1
            stack[-1][elem] = stack[-1].get(elem, 0) + count
        else:
            i += 1
    return stack[0]


def calculate_molar_mass(formula: str) -> float:
    """Calculate the molar mass of a chemical formula in g/mol using parsed element counts."""
    counts = parse_atom_counts(formula)
    if not counts:
        return 0.0
    total_mass = 0.0
    for elem, count in counts.items():
        if elem not in ATOMIC_MASSES:
            return 0.0
        total_mass += ATOMIC_MASSES[elem] * count
    return round(total_mass, 4)


def verify_reaction_balance(substances: list) -> tuple[bool, str]:
    """Verify conservation of atoms between reactants and products to ensure the chemical equation is balanced."""
    reactant_atoms: dict[str, int] = {}
    product_atoms: dict[str, int] = {}

    for sub in substances:
        counts = parse_atom_counts(sub.name)
        for elem, cnt in counts.items():
            total_cnt = cnt * sub.coefficient
            if sub.is_reactant:
                reactant_atoms[elem] = reactant_atoms.get(elem, 0) + total_cnt
            elif sub.is_product:
                product_atoms[elem] = product_atoms.get(elem, 0) + total_cnt

    if reactant_atoms == product_atoms and len(reactant_atoms) > 0:
        return True, "Balanced"
    return False, f"Warning - Unbalanced equation! Reactants: {reactant_atoms} vs Products: {product_atoms}"


@dataclass
class Substance:
    name: str = ""
    actual_mass: float = 0.0
    molar_mass: float = 0.0
    is_product: bool = False
    is_reactant: bool = False
    coefficient: int = 1

@dataclass
class State:
    reaction_input: str = "2H2 + O2 -> 2H2O"
    reaction_error: str = ""
    substances: list[Substance] = field(default_factory=list)
    balance_status: str = "Not checked"
    mass_error: str = ""
    show_heat_analysis: bool = False
    heat_input: str = ""
    limiting_reagent: str = "TBD"
    theoretical_yield: str = "TBD"
    remaining_masses: list[str] = field(default_factory=list)
    heat_analysis: str = "TBD"
    heat_per_mol_product: list[str] = field(default_factory=list)
    percent_yield: str = "TBD"
    
    want_limiting: bool = True
    want_theoretical: bool = True
    want_remaining: bool = True
    want_percent: bool = True
    want_heat_page: bool = False



# Page 1

@route
def index(state: State) -> Page:
    return reaction_entry_page(state)


@route
def reaction_entry_page(state: State) -> Page:
    state.show_heat_analysis = False
    default_rxn = state.reaction_input if state.reaction_input != "" else "2H2 + O2 -> 2H2O"
    content = [
        Header("Step 1: Enter Chemical Reaction"),
        Text("Please enter a balanced chemical reaction (e.g., 2H2 + O2 -> 2H2O):"),
        LineBreak()
    ]

    if state.reaction_error != "":
        content.append(Text(state.reaction_error))
        content.append(LineBreak())

    content.append(TextBox("reaction_input", default_rxn))
    content.append(LineBreak())
    content.append(Button("Parse & Next", parse_reaction))

    return Page(state, content)


@route
def parse_reaction(state: State, reaction_input: str) -> Page:
    """Validate chemical equation syntax (arrow '->', no stray '-', '+' between species, valid formulas) before parsing."""
    cleaned = reaction_input.strip()
    state.reaction_input = cleaned
    state.reaction_error = ""
    state.substances = []

    # 1. Check that '->' appears exactly once
    if cleaned.count("->") != 1:
        state.reaction_error = "Error: Invalid reaction format! Please include exactly one '->' arrow (e.g., 2H2 + O2 -> 2H2O)."
        return reaction_entry_page(state)

    # 2. Check for stray minus signs '-' (e.g., '2H2 + O2 - 2H2O' or '-->')
    without_arrow = cleaned.replace("->", "")
    if "-" in without_arrow:
        state.reaction_error = "Error: Stray '-' detected! Use '->' for the reaction arrow and '+' between substances."
        return reaction_entry_page(state)

    parts = cleaned.split("->")
    reactants_part = parts[0].strip()
    products_part = parts[1].strip()

    if reactants_part == "" or products_part == "":
        state.reaction_error = "Error: Both reactants (left of '->') and products (right of '->') are required."
        return reaction_entry_page(state)

    # 3. Validate and parse reactants
    for r in reactants_part.split("+"):
        term = r.strip()
        if term == "":
            state.reaction_error = "Error: Empty reactant term detected (check for extra or misplaced '+' signs)."
            return reaction_entry_page(state)
        coeff, formula = split_coeff_and_formula(term)
        # If spaces remain inside the formula after separating leading coefficient, user forgot '+'
        if " " in formula or formula == "":
            state.reaction_error = f"Error: Missing '+' sign or invalid spacing in '{term}'. Separate substances with '+'."
            return reaction_entry_page(state)
        mm = calculate_molar_mass(formula)
        if mm <= 0:
            state.reaction_error = f"Error: Unknown element or invalid chemical formula '{formula}'."
            return reaction_entry_page(state)
        state.substances.append(
            Substance(name=formula, coefficient=coeff, molar_mass=mm, is_reactant=True)
        )

    # 4. Validate and parse products
    for p in products_part.split("+"):
        term = p.strip()
        if term == "":
            state.reaction_error = "Error: Empty product term detected (check for extra or misplaced '+' signs)."
            return reaction_entry_page(state)
        coeff, formula = split_coeff_and_formula(term)
        if " " in formula or formula == "":
            state.reaction_error = f"Error: Missing '+' sign or invalid spacing in '{term}'. Separate substances with '+'."
            return reaction_entry_page(state)
        mm = calculate_molar_mass(formula)
        if mm <= 0:
            state.reaction_error = f"Error: Unknown element or invalid chemical formula '{formula}'."
            return reaction_entry_page(state)
        state.substances.append(
            Substance(name=formula, coefficient=coeff, molar_mass=mm, is_product=True)
        )

    _, state.balance_status = verify_reaction_balance(state.substances)
    return data_entry_page(state)


# Page 2
@route
def data_entry_page(state: State) -> Page:
    content = [
        Header("Step 2: Enter Reactant & Harvested Product Masses"),
        Text(f"Stoichiometry Check: {state.balance_status}"),
        LineBreak()
    ]

    if "Unbalanced" in state.balance_status:
        content.append(Text("Please go back and check your coeff number."))
        content.append(LineBreak())

    if state.mass_error != "":
        content.append(Text(state.mass_error))
        content.append(LineBreak())

    content.append(HorizontalRule())
    content.append(Header("Starting Reactant Masses (g)", 3))
    
    for i, sub in enumerate(state.substances):
        if sub.is_reactant:
            content.append(Text(f"Starting mass for {sub.name} (Base Molar Mass: {sub.molar_mass} g/mol, Coeff: {sub.coefficient}):"))
            content.append(TextBox(f"mass_{i}", str(sub.actual_mass)))
            content.append(LineBreak())

    content.append(HorizontalRule())
    content.append(Header("Harvested Product Amounts (g)", 3))
    content.append(Text("Enter actual harvested product mass in grams (leave as 0.0 if unknown):"))
    content.append(LineBreak())

    for i, sub in enumerate(state.substances):
        if sub.is_product:
            content.append(Text(f"Harvested mass for {sub.name} (Base Molar Mass: {sub.molar_mass} g/mol, Coeff: {sub.coefficient}):"))
            content.append(TextBox(f"mass_{i}", str(sub.actual_mass)))
            content.append(LineBreak())

    content.append(HorizontalRule())
    content.append(Button("Save Masses & Next", mass_save))
    content.append(Button("Back to Reaction", reaction_entry_page))
    
    return Page(state, content)

@route
def mass_save(state: State, **kwargs) -> Page:
    """Validate and save submitted substance masses from dynamically generated TextBoxes (mass_0, mass_1, ...)."""
    state.mass_error = ""
    for i, sub in enumerate(state.substances):
        key = f"mass_{i}"
        if key in kwargs:
            try:
                val = float(kwargs[key])
                sub.actual_mass = val
                if val < 0:
                    state.mass_error = "Error: Mass cannot be negative! Please enter values greater than or equal to 0."
            except ValueError:
                sub.actual_mass = 0.0
                state.mass_error = "Error: Invalid number entered! Please enter valid numeric masses."

    if state.mass_error != "":
        return data_entry_page(state)
                
    return options_page(state)

# Page 3
@route
def options_page(state: State) -> Page:
    return Page(state, [
        Header("Step 3: Select Desired Calculations"),
        Text("Check the specific data you want to get about this reaction:"),
        LineBreak(),
        
        Text("Calculate Limiting Reagent: "),
        CheckBox("want_limiting", True),
        LineBreak(),
        
        Text("Calculate Theoretical Yield: "),
        CheckBox("want_theoretical", True),
        LineBreak(),
        
        Text("Calculate Remaining Masses of Unreacted Reactants: "),
        CheckBox("want_remaining", True),
        LineBreak(),
        
        Text("Calculate Percent Yield: "),
        CheckBox("want_percent", True),
        LineBreak(),
        
        HorizontalRule(),
        Text("Do you want to include a Heat Analysis? (Checking this will open Page 4): "),
        CheckBox("want_heat_page", False),
        LineBreak(),
        LineBreak(),
        
        Button("Confirm Options", options_chose),
        Button("Back to Masses", data_entry_page)
    ])


@route
def options_chose(state: State, want_limiting: bool, want_theoretical: bool, 
                  want_remaining: bool, want_percent: bool, want_heat_page: bool) -> Page:
    state.want_limiting = want_limiting
    state.want_theoretical = want_theoretical
    state.want_remaining = want_remaining
    state.want_percent = want_percent
    state.want_heat_page = want_heat_page
    
    if state.want_heat_page:
        return heat_analysis_entry_page(state)
    else:
        state.show_heat_analysis = False
        return data_calculate(state)


# Page 4 (optional)
@route
def heat_analysis_entry_page(state: State) -> Page:
    return Page(state, [
        Header("Step 4: Heat Analysis Data"),
        Text("Please enter the Heat of Reaction (ΔH in kJ/mol of reaction):"),
        TextBox("heat_input", "-571.6"),
        Button("Calculate Results", heat_reaction_save),
        Button("Back to Options", options_page)
    ])


@route
def heat_reaction_save(state: State, heat_input: str) -> Page:
    state.show_heat_analysis = True
    state.heat_input = heat_input
    return data_calculate(state)


# Page 5
@route
def data_calculate(state: State) -> Page:
    reactants = [s for s in state.substances if s.is_reactant]
    products = [s for s in state.substances if s.is_product]

    if not reactants or not products or any(s.molar_mass <= 0 for s in state.substances):
        state.limiting_reagent = "Error: Invalid chemical formula or unknown element."
        state.theoretical_yield = "N/A"
        state.percent_yield = "N/A"
        state.remaining_masses = ["N/A"]
        state.heat_analysis = "N/A"
        state.heat_per_mol_product = []
        return result_page(state)

    # 1. Calculate reaction extent (moles / coefficient) to identify the limiting reagent
    min_extent = None
    extents = []
    for r in reactants:
        moles = r.actual_mass / r.molar_mass
        extent = moles / r.coefficient
        extents.append((extent, r))
        if min_extent is None or extent < min_extent:
            min_extent = extent

    limiting_names = [r.name for ext, r in extents if abs(ext - min_extent) < 1e-6]
    if state.want_limiting:
        state.limiting_reagent = ", ".join(limiting_names)
    else:
        state.limiting_reagent = "Skipped"

    # 2. Calculate theoretical yield
    theo_yields_str = []
    theo_yield_map = {}
    for p in products:
        theo_moles = min_extent * p.coefficient
        theo_mass = theo_moles * p.molar_mass
        theo_yield_map[p.name] = theo_mass
        theo_yields_str.append(f"{p.name}: {theo_mass:.2f} g ({theo_moles:.3f} mol)")

    if state.want_theoretical:
        state.theoretical_yield = " | ".join(theo_yields_str)
    else:
        state.theoretical_yield = "Skipped"

    # 3. Calculate remaining masses of unreacted species
    if state.want_remaining:
        rem_list = []
        for r in reactants:
            consumed_mass = (min_extent * r.coefficient) * r.molar_mass
            remaining_mass = max(0.0, r.actual_mass - consumed_mass)
            status = " (Limiting)" if remaining_mass < 1e-4 else ""
            rem_list.append(f"{r.name}: {remaining_mass:.2f} g remaining{status}")
        state.remaining_masses = rem_list
    else:
        state.remaining_masses = ["Skipped"]

    # 4. Calculate percent yield
    if state.want_percent:
        pct_list = []
        for p in products:
            theo_mass = theo_yield_map[p.name]
            if theo_mass > 0 and p.actual_mass > 0:
                pct = (p.actual_mass / theo_mass) * 100
                pct_list.append(f"{p.name}: {pct:.2f}%")
            elif p.actual_mass == 0:
                pct_list.append(f"{p.name}: 0.00% (No harvested mass entered)")
            else:
                pct_list.append(f"{p.name}: N/A")
        state.percent_yield = " | ".join(pct_list)
    else:
        state.percent_yield = "Skipped"

    # 5. Heat analysis (total heat flow, exo/endo classification, and heat flow per mole of each product)
    state.heat_per_mol_product = []
    if state.show_heat_analysis:
        try:
            delta_h = float(state.heat_input)
            total_heat = min_extent * delta_h
            if total_heat < 0:
                reaction_type = "Exothermic (releases heat)"
            elif total_heat > 0:
                reaction_type = "Endothermic (absorbs heat)"
            else:
                reaction_type = "Thermoneutral"
            state.heat_analysis = f"Total Heat Flow: {total_heat:.2f} kJ ({reaction_type})"

            for p in products:
                heat_per_mol_theo = delta_h / p.coefficient
                state.heat_per_mol_product.append(
                    f"{p.name}: {heat_per_mol_theo:.2f} kJ/mol of {p.name} produced"
                )
        except ValueError:
            state.heat_analysis = "Invalid ΔH input"
    else:
        state.heat_analysis = "Not Requested"
        
    return result_page(state)


@route
def result_page(state: State) -> Page:
    content = [
        Header("Your Chemical Stoichiometry & Reaction Report"),
        HorizontalRule(),
        Header("1. Reaction & Experimental Input Summary", 3),
        Text(f"Chemical Equation: {state.reaction_input}"),
        LineBreak(),
        Text(f"Stoichiometry Check: {state.balance_status}"),
        LineBreak(),
        Text("Starting Reactants Entered:"),
        LineBreak()
    ]

    for sub in state.substances:
        if sub.is_reactant:
            moles = sub.actual_mass / sub.molar_mass if sub.molar_mass > 0 else 0.0
            content.append(Text(f" - {sub.coefficient} {sub.name}: {sub.actual_mass:.2f} g ({moles:.3f} mol, Molar Mass: {sub.molar_mass} g/mol)"))
            content.append(LineBreak())

    content.append(Text("Harvested Products Entered:"))
    content.append(LineBreak())

    for sub in state.substances:
        if sub.is_product:
            moles = sub.actual_mass / sub.molar_mass if sub.molar_mass > 0 else 0.0
            content.append(Text(f" - {sub.coefficient} {sub.name}: {sub.actual_mass:.2f} g ({moles:.3f} mol, Molar Mass: {sub.molar_mass} g/mol)"))
            content.append(LineBreak())

    if state.show_heat_analysis:
        content.append(Text(f"Heat of Reaction (ΔH) Entered: {state.heat_input} kJ/mol"))
        content.append(LineBreak())

    content.append(HorizontalRule())
    content.append(Header("2. Stoichiometry Calculation Results", 3))
    content.append(Text(f"Limiting Reagent: {state.limiting_reagent}"))
    content.append(LineBreak())
    content.append(Text(f"Theoretical Yield: {state.theoretical_yield}"))
    content.append(LineBreak())
    content.append(Text(f"Percent Yield: {state.percent_yield}"))
    content.append(LineBreak())
    content.append(Text("Remaining Masses of Unreacted Species:"))
    content.append(LineBreak())
    
    for item in state.remaining_masses:
        content.append(Text(f" - {item}"))
        content.append(LineBreak())
        
    if state.show_heat_analysis:
        content.append(HorizontalRule())
        content.append(Header("3. Thermodynamic / Heat Analysis", 3))
        content.append(Text(state.heat_analysis))
        content.append(LineBreak())
        if state.heat_per_mol_product:
            content.append(Text("Heat Flow per Mole of Product:"))
            content.append(LineBreak())
            for h_item in state.heat_per_mol_product:
                content.append(Text(f" - {h_item}"))
                content.append(LineBreak())
        
    content.append(HorizontalRule())
    content.append(Button("Start New Calculation", reaction_entry_page))
    
    return Page(state, content)


start_server(State())
