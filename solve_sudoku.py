import tkinter as tk
from tkinter import messagebox

# --- Sudoku Solver Logic (Same as before) ---

def solve_sudoku(board):
    find = find_empty(board)
    if not find:
        return True
    else:
        row, col = find

    for i in range(1, 10):
        if is_valid(board, i, (row, col)):
            board[row][col] = i
            if solve_sudoku(board):
                return True
            board[row][col] = 0
    return False

def find_empty(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return (r, c)
    return None

def is_valid(board, num, pos):
    row, col = pos

    # Check row
    for c in range(9):
        if board[row][c] == num and col != c:
            return False

    # Check column
    for r in range(9):
        if board[r][col] == num and row != r:
            return False

    # Check 3x3 box
    box_r_start = (row // 3) * 3
    box_c_start = (col // 3) * 3

    for r in range(box_r_start, box_r_start + 3):
        for c in range(box_c_start, box_c_start + 3):
            if board[r][c] == num and (r, c) != pos:
                return False
    return True

# --- GUI Dashboard ---

class SudokuDashboard:
    def __init__(self, master):
        self.master = master
        master.title("Sudoku Solver Dashboard")

        self.cells = {} # Dictionary to hold Entry widgets for each cell
        self.original_puzzle = [] # Store the initial state for reset

        self.create_widgets()

    def create_widgets(self):
        # Create a frame for the Sudoku grid
        grid_frame = tk.Frame(self.master, padx=10, pady=10, bg="#f0f0f0")
        grid_frame.pack()

        # Create 9x9 Entry widgets for the Sudoku grid
        for r in range(9):
            for c in range(9):
                cell_frame = tk.Frame(grid_frame, width=40, height=40, relief="solid", borderwidth=1, bg="white")
                cell_frame.grid(row=r, column=c, padx=0, pady=0)
                cell_frame.grid_propagate(False) # Prevent frame from resizing to content

                entry = tk.Entry(cell_frame, width=2, font=("Arial", 18), justify="center",
                                 relief="flat", bg="white", fg="black")
                entry.pack(expand=True, fill="both")

                # Add styling for 3x3 blocks
                if r % 3 == 0 and r != 0:
                    cell_frame.config(borderwidth=2, highlightbackground="black", highlightthickness=1, highlightcolor="black", bd=2)
                if c % 3 == 0 and c != 0:
                    cell_frame.config(borderwidth=2, highlightbackground="black", highlightthickness=1, highlightcolor="black", bd=2)

                self.cells[(r, c)] = entry

        # Create buttons
        button_frame = tk.Frame(self.master, pady=10)
        button_frame.pack()

        solve_button = tk.Button(button_frame, text="Solve", command=self.solve_puzzle, font=("Arial", 12), bg="#4CAF50", fg="white")
        solve_button.pack(side=tk.LEFT, padx=5)

        reset_button = tk.Button(button_frame, text="Reset", command=self.reset_puzzle, font=("Arial", 12), bg="#FF9800", fg="white")
        reset_button.pack(side=tk.LEFT, padx=5)

        clear_button = tk.Button(button_frame, text="Clear All", command=self.clear_all, font=("Arial", 12), bg="#F44336", fg="white")
        clear_button.pack(side=tk.LEFT, padx=5)

        # Example puzzle loader
        example_button = tk.Button(button_frame, text="Load Example", command=self.load_example_puzzle, font=("Arial", 12), bg="#2196F3", fg="white")
        example_button.pack(side=tk.LEFT, padx=5)

    def get_board_from_gui(self):
        board = [[0 for _ in range(9)] for _ in range(9)]
        for r in range(9):
            for c in range(9):
                value = self.cells[(r, c)].get()
                try:
                    num = int(value)
                    if 1 <= num <= 9:
                        board[r][c] = num
                    else:
                        messagebox.showerror("Invalid Input", f"Cell ({r+1},{c+1}) contains an invalid number '{value}'. Please enter 1-9 or leave blank.")
                        return None
                except ValueError:
                    board[r][c] = 0 # Empty cell

        return board

    def display_board_on_gui(self, board):
        for r in range(9):
            for c in range(9):
                entry = self.cells[(r, c)]
                entry.config(fg="black") # Reset color

                if self.original_puzzle and self.original_puzzle[r][c] == 0 and board[r][c] != 0:
                    entry.config(fg="blue", font=("Arial", 18, "bold")) # Highlight solved numbers
                
                entry.delete(0, tk.END)
                if board[r][c] != 0:
                    entry.insert(0, str(board[r][c]))
                
                # Make original numbers read-only after solving for clarity
                if self.original_puzzle and self.original_puzzle[r][c] != 0:
                    entry.config(state='readonly')
                else:
                    entry.config(state='normal')


    def solve_puzzle(self):
        current_board = self.get_board_from_gui()
        if current_board is None: # An error occurred during input parsing
            return

        # Store the current state to differentiate original numbers from solved ones
        self.original_puzzle = [row[:] for row in current_board] 

        if solve_sudoku(current_board):
            self.display_board_on_gui(current_board)
            messagebox.showinfo("Sudoku Solved", "The Sudoku puzzle has been solved!")
        else:
            messagebox.showerror("No Solution", "No solution exists for the given Sudoku puzzle or it's invalid.")
            self.display_board_on_gui(self.original_puzzle) # Display original invalid puzzle

    def reset_puzzle(self):
        if not self.original_puzzle:
            self.clear_all()
            return

        # Restore the board to its state before the last solve attempt
        for r in range(9):
            for c in range(9):
                entry = self.cells[(r, c)]
                entry.config(state='normal', fg="black", font=("Arial", 18)) # Make editable again
                entry.delete(0, tk.END)
                if self.original_puzzle[r][c] != 0:
                    entry.insert(0, str(self.original_puzzle[r][c]))
        self.original_puzzle = [] # Clear original state after reset

    def clear_all(self):
        for r in range(9):
            for c in range(9):
                entry = self.cells[(r, c)]
                entry.config(state='normal', fg="black", font=("Arial", 18))
                entry.delete(0, tk.END)
        self.original_puzzle = []

    def load_example_puzzle(self):
        self.clear_all() # Clear current board first
        example_board = [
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
        self.display_board_on_gui(example_board)
        self.original_puzzle = [row[:] for row in example_board] # Store for reset


# Main application entry point
root = tk.Tk()
app = SudokuDashboard(root)
root.mainloop()