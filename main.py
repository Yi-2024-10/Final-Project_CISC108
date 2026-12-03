from dataclasses import dataclass, field
from drafter import *

# Global constant dictionary mapping element symbols to atomic masses (g/mol)
ATOMIC_MASSES = {
    "H": 1.008, "He": 4.0026, "Li": 6.94, "Be": 9.0122, "B": 10.81, "C": 12.011,
    "N": 14.007, "O": 15.999, "F": 18.998, "Ne": 20.180, "Na": 22.990, "Mg": 24.305,
    "Al": 26.982, "Si": 28.085, "P": 30.974, "S": 32.06, "Cl": 35.45, "Ar": 39.948,
    "K": 39.098, "Ca": 40.078, "Ti": 47.867, "Cr": 51.996, "Mn": 54.938, "Fe": 55.845,
    "Cu": 63.546, "Zn": 65.38, "Br": 79.904, "Ag": 107.87, "I": 126.90, "Ba": 137.33,
    "Au": 196.97, "Hg": 200.59, "Pb": 207.2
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

def calculate_molar_mass(formula: str) -> float:
    """Parse a chemical formula and calculate its molar mass in g/mol (supports parentheses, e.g., Ca(OH)2).
    
    Uses a list as a stack to track subtotals for nested/grouped parentheses:
    pushes a new 0.0 subtotal on '(', and pops, multiplies by the subscript, and adds to the outer level on ')'.
    """
    stack = [0.0]
    i = 0
    n = len(formula)
    while i < n:
        ch = formula[i]
        if ch == "(":
            stack.append(0.0)
            i += 1
        elif ch == ")":
            i += 1
            num_str = ""
            while i < n and formula[i].isdigit():
                num_str += formula[i]
                i += 1
            mult = int(num_str) if num_str else 1
            group_mass = stack.pop() * mult
            stack[-1] += group_mass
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
            mass = ATOMIC_MASSES.get(elem, 0.0)
            stack[-1] += mass * count
        else:
            i += 1
    return round(stack[0], 4)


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
    substances: list[Substance] = field(default_factory=list)
    show_heat_analysis: bool = False
    heat_input: str = ""
    limiting_reagent: str = "TBD"
    theoretical_yield: str = "TBD"
    remaining_masses: list[str] = field(default_factory=list)
    heat_analysis: str = "TBD"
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
    return Page(state, [
        Header("Step 1: Enter Chemical Reaction"),
        Text("Please enter a balanced chemical reaction (e.g., 2H2 + O2 -> 2H2O):"),
        TextBox("reaction_input", "2H2 + O2 -> 2H2O"),
        Button("Parse & Next", parse_reaction)
    ])

@route
def parse_reaction(state: State, reaction_input: str) -> Page:
    state.substances = []
    if "->" in reaction_input:
        parts = reaction_input.split("->")
        reactants_part = parts[0]
        products_part = parts[1]
        for r in reactants_part.split("+"):
            if r.strip():
                coeff, formula = split_coeff_and_formula(r)
                mm = calculate_molar_mass(formula)
                state.substances.append(
                    Substance(name=formula, coefficient=coeff, molar_mass=mm, is_reactant=True)
                )
        for p in products_part.split("+"):
            if p.strip():
                coeff, formula = split_coeff_and_formula(p)
                mm = calculate_molar_mass(formula)
                state.substances.append(
                    Substance(name=formula, coefficient=coeff, molar_mass=mm, is_product=True)
                )
    else:
        state.substances = [
            Substance(name="Reactant A", is_reactant=True),
            Substance(name="Product B", is_product=True)
        ]
        
    return data_entry_page(state)


# Page 2
@route
def data_entry_page(state: State) -> Page:
    content = [
        Header("Step 2: Enter Substance Masses"),
        Text("Enter the mass (in grams) for each substance (for products, enter actual yield if known):")
    ]
    
    for i, sub in enumerate(state.substances):
        role_text = "Reactant" if sub.is_reactant else "Product"
        content.append(Text(f"Mass for {sub.coefficient}{sub.name} ({role_text}, Molar Mass: {sub.molar_mass} g/mol):"))
        content.append(TextBox(f"mass_{i}", str(sub.actual_mass)))

    content.append(Button("Save Masses & Next", mass_save))
    content.append(Button("Back to Reaction", reaction_entry_page))
    
    return Page(state, content)

@route
def mass_save(state: State, **kwargs) -> Page:
    """Save submitted substance masses from dynamically generated TextBoxes (mass_0, mass_1, ...) using **kwargs and try/except validation."""
    for i, sub in enumerate(state.substances):
        key = f"mass_{i}"
        if key in kwargs:
            try:
                sub.actual_mass = float(kwargs[key])
            except ValueError:
                sub.actual_mass = 0.0
                
    return options_page(state)


# Page 3
@route
def options_page(state: State) -> Page:
    return Page(state, [
        Header("Step 3: Select Desired Calculations"),
        Text("Check the specific data you want to get about this reaction:"),
        
        Text("Calculate Limiting Reagent:"),
        CheckBox("want_limiting", True),
        
        Text("Calculate Theoretical Yield:"),
        CheckBox("want_theoretical", True),
        
        Text("Calculate Remaining Masses of Reactants:"),
        CheckBox("want_remaining", True),
        
        Text("Calculate Percent Yield:"),
        CheckBox("want_percent", True),
        
        HorizontalRule(),
        Text("Do you want to include a Heat Analysis? (Checking this will open Page 4)"),
        CheckBox("want_heat_page", False),
        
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
        Text("Please enter the Heat of Reaction (ΔH in kJ/mol):"),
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

    # 3. Calculate remaining masses of excess reactants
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
                pct_list.append(f"{p.name}: 0.00% (No actual mass entered)")
            else:
                pct_list.append(f"{p.name}: N/A")
        state.percent_yield = " | ".join(pct_list)
    else:
        state.percent_yield = "Skipped"

    # 5. Heat analysis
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
            state.heat_analysis = f"{total_heat:.2f} kJ ({reaction_type}, ΔH = {delta_h} kJ/mol)"
        except ValueError:
            state.heat_analysis = "Invalid ΔH input"
    else:
        state.heat_analysis = "Not Requested"
        
    return result_page(state)

@route
def result_page(state: State) -> Page:
    content = [
        Header("Step 5: Calculation Results"),
        Text(f"Limiting Reagent: {state.limiting_reagent}"),
        Text(f"Theoretical Yield: {state.theoretical_yield}"),
        Text(f"Percent Yield: {state.percent_yield}"),
        Text("Remaining Masses:")
    ]
    
    for item in state.remaining_masses:
        content.append(Text(f" - {item}"))
        
    if state.show_heat_analysis:
        content.append(HorizontalRule())
        content.append(Header("Heat Analysis Result"))
        content.append(Text(state.heat_analysis))
        
    content.append(HorizontalRule())
    content.append(Button("Start New Calculation", reaction_entry_page))
    
    return Page(state, content)


start_server(State())
