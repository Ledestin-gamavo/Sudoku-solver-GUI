"""
Sudoku 4x4 Solver Module

This module implements a complete Constraint Programming solver for 4x4 Sudoku puzzles.
It demonstrates the key concepts of CP:
- Modeling (variables, domains, constraints)
- Filtering (AC-3 arc consistency)
- Backtracking with Forward Checking
- Heuristics (MRV, Degree, LCV)
- Step-by-step execution for educational purposes
    
"""

# Sudoku grid size
N = 4
BOX_SIZE = 2

# Cell names: R1C2, R1C2, ..., R4C4
def cell_name(row, col):
    return f"R{row + 1}C{col + 1}"

def get_all_cells():
    return [cell_name(r, c) for r in range(N) for c in range(N)] 

def get_row_cells(row):
    return [cell_name(row, c) for c in range(N)]

def get_col_cells(col):
    return [cell_name(r, col) for r in range(N)]

def get_box_cells(row, col):
    """Returns cells in the same 2x2 box as (row, col)"""
    box_row = (row // BOX_SIZE) * BOX_SIZE
    box_col = (col // BOX_SIZE) * BOX_SIZE
    return [cell_name(r, c) for r in range(box_row, box_row + BOX_SIZE)
                              for c in range(box_col, box_col + BOX_SIZE)]
    
# CSP REPRESENTATION

class SudokuCSP:
    """
    Represents a 4x4 Sudoku puzzle as a CSP.
    
    Attributes:
        variables: list of 16 cell names (R1C1, R1C2, ..., R4C4)
        domains: dict {variable: list of possible values}
        constraints: list of constraint tuples
        steps: list of step dictionaries for visualization
    """
    
    def __init__(self, puzzle=None):
        """
        Initialize a Sudoku CSP.
        
        Args:
            puzzle: 4x4 list of lists, 0 represents empty cell
                    Example: [[1,0,0,4], [0,0,0,0], [0,0,0,0], [0,0,0,0]]
        """
        self.variables = get_all_cells()
        
        # Initialize domains: all cells have values 1-4 by default
        self.domains = {var: list(range(1, N+1)) for var in self.variables}
        
        # Apply puzzle constraints (fixed values)
        if puzzle:
            for r in range(N):
                for c in range(N):
                    if puzzle[r][c] != 0:
                        var = cell_name(r, c)
                        self.domains[var] = [puzzle[r][c]]
        
        # Build constraints
        self.constraints = []
        
        # Row constraints: AllDifferent in each row
        for r in range(N):
            cells = get_row_cells(r)
            for i in range(N):
                for j in range(i+1, N):
                    self.constraints.append(("neq", cells[i], cells[j]))
        
        # Column constraints: AllDifferent in each column
        for c in range(N):
            cells = get_col_cells(c)
            for i in range(N):
                for j in range(i+1, N):
                    self.constraints.append(("neq", cells[i], cells[j]))
        
        # Box constraints: AllDifferent in each 2x2 box
        for r in range(0, N, BOX_SIZE):
            for c in range(0, N, BOX_SIZE):
                cells = get_box_cells(r, c)
                for i in range(len(cells)):
                    for j in range(i+1, len(cells)):
                        self.constraints.append(("neq", cells[i], cells[j]))
        
        # Step tracking for visualization
        self.steps = []
    
    def get_grid(self):
        """Return the current grid as a 4x4 list."""
        grid = [[0]*N for _ in range(N)]
        for r in range(N):
            for c in range(N):
                var = cell_name(r, c)
                if len(self.domains[var]) == 1:
                    grid[r][c] = self.domains[var][0]
        return grid
    
    def get_domain_size(self, var):
        """Return the size of the domain for a given variable."""
        return len(self.domains[var])
    
    def is_complete(self):
        """Check if all variables have domain size 1."""
        return all(len(self.domains[var]) == 1 for var in self.variables)
    
    def is_consistent(self):
        """Check if any domain is empty."""
        return all(len(self.domains[var]) > 0 for var in self.variables)
    
    def record_step(self, step_type, message, var=None, removed=None):
        """
        Record a step for visualization.
        
        Args:
            step_type: "filter", "ac3", "backtrack", "fc", "heuristic", "solution"
            message: description of the step
            var: variable affected (optional)
            removed: list of removed values (optional)
        """
        self.steps.append({
            "type": step_type,
            "message": message,
            "var": var,
            "removed": removed,
            "grid": self.get_grid(),
            "domains": {v: d[:] for v, d in self.domains.items()}
        })
        
# CONSTRAINT CHECKING

def check_constraint(constraint, val1, val2):
    """
    Check if a binary constraint is satisfied.
    
    Args:
        constraint: tuple (type, var1, var2)
        val1: value of var1
        val2: value of var2
    
    Returns:
        bool: True if constraint is satisfied
    """
    ctype = constraint[0]
    if ctype == "eq":
        return val1 == val2
    elif ctype == "neq":
        return val1 != val2
    elif ctype == "lt":
        return val1 < val2
    elif ctype == "lte":
        return val1 <= val2
    elif ctype == "gt":
        return val1 > val2
    elif ctype == "gte":
        return val1 >= val2
    raise ValueError(f"Unknown constraint type: {ctype}")

# FILTERING: NODE CONSISTENCY

def node_consistency(csp):
    """
    Apply node consistency: remove values that violate unary constraints.
    For Sudoku, this is already handled during initialization (fixed values).
    
    This function is included for completeness of the CP pipeline.
    
    Args:
        csp: SudokuCSP object
    
    Returns:
        bool: True if consistent, False if a domain becomes empty
    """
    # In Sudoku, there are no unary constraints beyond fixed values
    # which are already applied in __init__
    return True

# FILTERING: ARC CONSISTENCY (AC-3)

def revise(csp, x, y, constraint):
    """
    Revise the arc (x, y) for a given constraint.
    Removes values from D_x that have no support in D_y.
    
    Args:
        csp: SudokuCSP object
        x: first variable
        y: second variable
        constraint: constraint tuple
    
    Returns:
        bool: True if D_x was modified
    """
    modified = False
    to_remove = []
    
    for val_x in csp.domains[x]:
        has_support = False
        for val_y in csp.domains[y]:
            if check_constraint(constraint, val_x, val_y):
                has_support = True
                break
        if not has_support:
            to_remove.append(val_x)
            modified = True
    
    if modified:
        for val in to_remove:
            csp.domains[x].remove(val)
        csp.record_step("filter", f"Removed {to_remove} from {x}", x, to_remove)
    
    return modified


def ac3(csp):
    """
    AC-3 algorithm for arc consistency.
    
    Args:
        csp: SudokuCSP object
    
    Returns:
        bool: True if arc-consistent, False if inconsistency detected
    """
    # Initialize queue with all arcs
    queue = []
    for constraint in csp.constraints:
        _, x, y = constraint
        queue.append((x, y, constraint))
        queue.append((y, x, constraint))
    
    csp.record_step("ac3", "Starting AC-3 filtering...")
    
    while queue:
        x, y, constraint = queue.pop(0)
        
        if revise(csp, x, y, constraint):
            if len(csp.domains[x]) == 0:
                csp.record_step("ac3", f"Domain of {x} became empty! Inconsistency detected.")
                return False
            
            # Add all arcs (z, x) where z is a neighbor of x (z != y)
            for other_constraint in csp.constraints:
                _, a, b = other_constraint
                if a == x and b != y:
                    queue.append((b, x, other_constraint))
                elif b == x and a != y:
                    queue.append((a, x, other_constraint))
    
    csp.record_step("ac3", "AC-3 completed. Point fixe reached.")
    return True

# HEURISTICS

def mrv(csp, assigned):
    """
    MRV (Minimum Remaining Values) heuristic.
    Selects the unassigned variable with the smallest domain.
    
    Args:
        csp: SudokuCSP object
        assigned: set of assigned variables
    
    Returns:
        str: variable name
    """
    unassigned = [v for v in csp.variables if v not in assigned]
    return min(unassigned, key=lambda v: len(csp.domains[v]))


def degree(csp, var, assigned):
    """
    Calculate the degree of a variable: number of constraints
    linking it to other unassigned variables.
    
    Args:
        csp: SudokuCSP object
        var: variable name
        assigned: set of assigned variables
    
    Returns:
        int: number of unassigned neighbors
    """
    neighbors = set()
    for constraint in csp.constraints:
        _, a, b = constraint
        if a == var and b not in assigned:
            neighbors.add(b)
        elif b == var and a not in assigned:
            neighbors.add(a)
    return len(neighbors)


def mrv_with_degree(csp, assigned):
    """
    MRV heuristic with degree tie-breaking.
    Selects the unassigned variable with the smallest domain.
    In case of tie, selects the one with the highest degree.
    
    Args:
        csp: SudokuCSP object
        assigned: set of assigned variables
    
    Returns:
        str: variable name
    """
    unassigned = [v for v in csp.variables if v not in assigned]
    
    # Find minimum domain size
    min_size = min(len(csp.domains[v]) for v in unassigned)
    candidates = [v for v in unassigned if len(csp.domains[v]) == min_size]
    
    # If tie, choose the one with highest degree
    if len(candidates) > 1:
        return max(candidates, key=lambda v: degree(csp, v, assigned))
    
    return candidates[0]


def count_conflicts(csp, var, val, assigned):
    """
    Count potential conflicts when assigning var = val.
    Used by LCV heuristic.
    
    Args:
        csp: SudokuCSP object
        var: variable to assign
        val: value to test
        assigned: set of assigned variables
    
    Returns:
        int: number of conflicts
    """
    conflicts = 0
    for other_var in csp.variables:
        if other_var not in assigned and other_var != var:
            for constraint in csp.constraints:
                _, a, b = constraint
                if (a == var and b == other_var) or (a == other_var and b == var):
                    # Check if val conflicts with any value in other_var's domain
                    for other_val in csp.domains[other_var]:
                        if a == var:
                            if not check_constraint(constraint, val, other_val):
                                conflicts += 1
                        else:
                            if not check_constraint(constraint, other_val, val):
                                conflicts += 1
    return conflicts


def lcv(csp, var, assigned):
    """
    LCV (Least Constraining Value) heuristic.
    Orders values by number of conflicts (ascending).
    
    Args:
        csp: SudokuCSP object
        var: variable to assign
        assigned: set of assigned variables
    
    Returns:
        list: ordered values
    """
    values = csp.domains[var][:]
    values.sort(key=lambda v: count_conflicts(csp, var, v, assigned))
    return values

# FORWARD CHECKING

def forward_checking(csp, var, val, assigned):
    """
    Forward Checking: after assigning var = val, filter domains of neighbors.
    
    Args:
        csp: SudokuCSP object
        var: assigned variable
        val: assigned value
        assigned: set of assigned variables
    
    Returns:
        bool: True if consistent, False if a domain becomes empty
    """
    for other_var in csp.variables:
        if other_var not in assigned and other_var != var:
            for constraint in csp.constraints:
                _, a, b = constraint
                if (a == var and b == other_var) or (a == other_var and b == var):
                    to_remove = []
                    for other_val in csp.domains[other_var]:
                        if a == var:
                            if not check_constraint(constraint, val, other_val):
                                to_remove.append(other_val)
                        else:
                            if not check_constraint(constraint, other_val, val):
                                to_remove.append(other_val)
                    
                    if to_remove:
                        for v in to_remove:
                            csp.domains[other_var].remove(v)
                        csp.record_step("fc", f"FC: Removed {to_remove} from {other_var}", 
                                        other_var, to_remove)
                        
                        if len(csp.domains[other_var]) == 0:
                            csp.record_step("fc", f"Domain of {other_var} became empty!")
                            return False
    
    return True

# BACKTRACKING WITH PROPAGATION

def backtrack(csp, assigned=None, step_count=0, use_mrv=True, use_lcv=True, use_fc=True, use_degree=True):
    """
    Backtracking search with optional heuristics and propagation.
    
    Args:
        csp: SudokuCSP object
        assigned: set of assigned variables
        step_count: counter for recording steps
        use_mrv: boolean, enable MRV heuristic
        use_lcv: boolean, enable LCV heuristic
        use_fc: boolean, enable Forward Checking
        use_degree: boolean, enable Degree heuristic (tie-breaker for MRV)
    
    Returns:
        bool: True if solution found, False otherwise
    """
    if assigned is None:
        assigned = set()
    
    # Check if complete
    if csp.is_complete():
        csp.record_step("solution", "Solution found!")
        return True
    
    # Select variable
    if use_mrv:
        if use_degree:
            var = mrv_with_degree(csp, assigned)
            csp.record_step("heuristic", f"MRV+Degree chose {var} (domain size {len(csp.domains[var])})", var)
        else:
            var = mrv(csp, assigned)
            csp.record_step("heuristic", f"MRV chose {var} (domain size {len(csp.domains[var])})", var)
    else:
        for v in csp.variables:
            if v not in assigned:
                var = v
                break
    
    # Order values
    if use_lcv:
        values = lcv(csp, var, assigned)
        csp.record_step("heuristic", f"LCV ordered values for {var}: {values}", var)
    else:
        values = csp.domains[var][:]
    
    for val in values:
        # Save current state for backtracking
        saved_domains = {v: csp.domains[v][:] for v in csp.variables}
        saved_steps_len = len(csp.steps)
        
        # Assign value
        csp.domains[var] = [val]
        assigned.add(var)
        
        csp.record_step("backtrack", f"Assigned {var} = {val}", var)
        
        # Forward Checking
        consistent = True
        if use_fc:
            consistent = forward_checking(csp, var, val, assigned)
        
        # Recursive search
        if consistent and backtrack(csp, assigned, step_count+1, use_mrv, use_lcv, use_fc, use_degree):
            return True
        
        # Backtrack: restore state
        for v in csp.variables:
            csp.domains[v] = saved_domains[v]
        # Remove steps added in this branch
        csp.steps = csp.steps[:saved_steps_len]
        assigned.remove(var)
    
    csp.record_step("backtrack", f"No value works for {var}, backtracking...", var)
    return False

# MAIN SOLVER

def solve_sudoku(puzzle, use_ac3=True, use_mrv=True, use_lcv=True, use_fc=True, use_degree=True):
    """
    Main Sudoku solver with all CP techniques.
    
    Args:
        puzzle: 4x4 list of lists (0 for empty cells)
        use_ac3: boolean, enable AC-3 preprocessing
        use_mrv: boolean, enable MRV
        use_lcv: boolean, enable LCV
        use_fc: boolean, enable Forward Checking
        use_degree: boolean, enable Degree heuristic (tie-breaker)
    
    Returns:
        tuple: (solution_grid, steps, success)
    """
    csp = SudokuCSP(puzzle)
    
    csp.record_step("filter", "Node consistency applied (fixed values set)")
    
    if use_ac3:
        if not ac3(csp):
            return None, csp.steps, False
    
    success = backtrack(csp, use_mrv=use_mrv, use_lcv=use_lcv, use_fc=use_fc, use_degree=use_degree)
    
    if success:
        return csp.get_grid(), csp.steps, True
    else:
        return None, csp.steps, False

# UTILITY FUNCTIONS

def print_grid(grid):
    """Pretty print a Sudoku grid."""
    print("-" * 11)
    for r in range(N):
        row_str = "|"
        for c in range(N):
            val = grid[r][c] if grid[r][c] != 0 else "."
            row_str += f" {val}"
            if c % BOX_SIZE == BOX_SIZE-1:
                row_str += " |"
        print(row_str)
        if r % BOX_SIZE == BOX_SIZE-1:
            print("-" * 11)


def grid_to_string(grid):
    """Convert grid to string representation."""
    lines = []
    lines.append("-" * 11)
    for r in range(N):
        row_str = "|"
        for c in range(N):
            val = grid[r][c] if grid[r][c] != 0 else "."
            row_str += f" {val}"
            if c % BOX_SIZE == BOX_SIZE-1:
                row_str += " |"
        lines.append(row_str)
        if r % BOX_SIZE == BOX_SIZE-1:
            lines.append("-" * 11)
    return "\n".join(lines)


def print_step_summary(steps):
    """Print a summary of recorded steps."""
    types = {}
    for step in steps:
        t = step["type"]
        types[t] = types.get(t, 0) + 1
    print("\nStep summary:")
    for t, count in types.items():
        print(f"  {t}: {count}")
