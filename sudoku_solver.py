import tkinter as tk
from tkinter import messagebox

# --- Sudoku Solver Logic (Backtracking) ---

def find_empty_location(board):
    """Finds the next empty cell (marked by 0) on the board."""
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return (row, col) # (row, col)
    return None # No empty location found

def is_safe(board, row, col, num):
    """Checks if 'num' is safe to place at board[row][col]
       by checking the row, column, and 3x3 box."""
    # Check row
    if num in board[row]:
        return False
    
    # Check column
    for r in range(9):
        if board[r][col] == num:
            return False
            
    # Check 3x3 box
    box_start_row = row - row % 3
    box_start_col = col - col % 3
    for r in range(box_start_row, box_start_row + 3):
        for c in range(box_start_col, box_start_col + 3):
            if board[r][c] == num:
                return False
                
    return True

def solve_sudoku(board):
    """The main backtracking function to solve the puzzle."""
    empty = find_empty_location(board)
    
    # Base case: If no empty spot is found, the puzzle is solved.
    if not empty:
        return True 
        
    row, col = empty
    
    # Try numbers 1 through 9
    for num in range(1, 10):
        if is_safe(board, row, col, num):
            # Place the number
            board[row][col] = num
            
            # Recurse: If the rest of the board can be solved with this number, done.
            if solve_sudoku(board):
                return True
            
            # Backtrack: If the current number leads to no solution, reset the cell to 0
            # and try the next number in the loop.
            board[row][col] = 0
            
    return False

# --- GUI Implementation (Tkinter) ---

class SudokuSolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver")
        
        # Default puzzle (0 represents an empty cell)
        self.initial_puzzle = [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9]
        ]
        
        # 9x9 grid of Tkinter Entry widgets to hold the Sudoku numbers
        self.cells = [[None for _ in range(9)] for _ in range(9)]
        
        self._create_widgets()
        self._load_initial_puzzle() # Load the puzzle after creating widgets

    def _create_widgets(self):
        # Create the grid of entry fields
        for row in range(9):
            for col in range(9):
                # Apply special background colors for 3x3 boxes for visual grouping
                bg_color = 'light gray' if (row // 3 + col // 3) % 2 == 0 else 'white'
                
                cell = tk.Entry(self.root, width=3, justify='center', 
                                font=('Arial', 24, 'bold'), 
                                bg=bg_color, bd=1, relief="solid")
                
                # Use grid to place the cell, and add padding for the 3x3 box lines
                padx_val = (3, 1) if (col + 1) % 3 == 0 and col != 8 else 1
                pady_val = (3, 1) if (row + 1) % 3 == 0 and row != 8 else 1
                
                cell.grid(row=row, column=col, padx=padx_val, pady=pady_val, ipady=5)
                self.cells[row][col] = cell

        # Create Solve and Clear buttons
        solve_button = tk.Button(self.root, text="Solve", command=self.solve, 
                                 font=('Arial', 14), bg='green', fg='white')
        solve_button.grid(row=9, column=0, columnspan=5, pady=20)
        
        clear_button = tk.Button(self.root, text="Clear", command=self.clear, 
                                 font=('Arial', 14), bg='red', fg='white')
        clear_button.grid(row=9, column=5, columnspan=4, pady=20)

    def _load_initial_puzzle(self):
        """Loads the initial_puzzle into the GUI, marking initial numbers as read-only."""
        for row in range(9):
            for col in range(9):
                num = self.initial_puzzle[row][col]
                entry = self.cells[row][col]
                entry.delete(0, tk.END)
                if num != 0:
                    entry.insert(0, str(num))
                    # Make the initial numbers look different (e.g., darker font, read-only)
                    entry.config(fg='black', state='readonly') 
                else:
                    # Keep empty cells editable for manual input
                    entry.config(fg='blue', state='normal')
    
    def _get_board_from_gui(self):
        """Extracts the current board state from the GUI Entry widgets."""
        board = []
        for row in range(9):
            row_values = []
            for col in range(9):
                # Temporarily change state to normal to read the value if it's read-only
                cell = self.cells[row][col]
                current_state = cell.cget("state")
                if current_state == 'readonly':
                    cell.config(state='normal')
                
                value = cell.get().strip()
                
                # Restore state
                if current_state == 'readonly':
                    cell.config(state='readonly')
                    
                if value.isdigit() and 1 <= int(value) <= 9:
                    row_values.append(int(value))
                elif value == "":
                    row_values.append(0)
                else:
                    # Found an invalid character
                    messagebox.showerror("Input Error", f"Invalid input '{value}' found at Row {row+1}, Column {col+1}. Please enter numbers 1-9 or leave blank.")
                    return None
            board.append(row_values)
        return board


    def _update_gui_with_board(self, board):
        """Updates the GUI Entry widgets with the solved board,
           highlighting the solved numbers in a different color."""
        # Get the initial board to compare against (numbers already in the grid)
        initial_board_flat = [self.initial_puzzle[r][c] for r in range(9) for c in range(9)]
        
        for row in range(9):
            for col in range(9):
                new_num = board[row][col]
                entry = self.cells[row][col]
                
                # Temporarily allow writing to the entry field
                current_state = entry.cget("state")
                if current_state == 'readonly':
                    entry.config(state='normal')

                # Only fill and style if the cell was originally empty (0)
                if self.initial_puzzle[row][col] == 0 and new_num != 0:
                    entry.delete(0, tk.END)
                    entry.insert(0, str(new_num))
                    entry.config(fg='green', state='readonly') # Solved numbers are green and read-only
                elif self.initial_puzzle[row][col] != 0:
                    # Restore read-only state and original black color for initial numbers
                    entry.config(fg='black', state='readonly')
                
                # Restore state for any empty cells that were user-entered/cleared
                if current_state == 'normal' and self.initial_puzzle[row][col] == 0:
                     entry.config(state='normal', fg='blue')


    def clear(self):
        """Clears all user-entered cells in the Sudoku grid and resets to the initial puzzle."""
        self._load_initial_puzzle()
        messagebox.showinfo("Cleared", "User-entered numbers have been cleared and the puzzle is reset.")

    def solve(self):
        """Action handler for the Solve button."""
        # The user may have manually entered numbers, so we extract the current GUI state.
        current_board = self._get_board_from_gui()
        
        if current_board is None:
            return # Error already shown
            
        # Create a deep copy of the board to solve
        board_to_solve = [row[:] for row in current_board]
        
        # 

        if solve_sudoku(board_to_solve):
            self._update_gui_with_board(board_to_solve)
            messagebox.showinfo("Solved!", "Sudoku puzzle has been solved successfully.")
        else:
            messagebox.showerror("No Solution", "The provided Sudoku puzzle has no valid solution.")

# --- Main Execution ---

if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuSolverGUI(root)
    root.mainloop()