import tkinter as tk
from tkinter import scrolledtext
import tkinter.font as tkfont

# Import compiler phases
from lexer import tokenize
from parser import parse
from semantic import analyze
from irgen import generate_ir
from optimizer import optimize_ir
from codegen import generate_code
from vm import run_vm


# -----------------------------
# Run Compiler Pipeline
# -----------------------------


def run_code():
    source_code = editor.get("1.0", tk.END)

    output_area.config(state=tk.NORMAL)
    output_area.delete("1.0", tk.END)

    try:
        # Phase 1: Lexer
        tokens = tokenize(source_code)

        # Phase 2: Parser
        ast = parse(tokens)

        # Phase 3: Semantic Analysis
        analyze(ast)

        # Phase 4: IR Generation
        ir = generate_ir(ast)

        # Phase 5: Optimization
        optimized_ir = optimize_ir(ir)

        # Phase 6: Code Generation
        bytecode = generate_code(optimized_ir)

        # Phase 7: Virtual Machine
        result = run_vm(bytecode)

        output_area.insert(tk.END, result if result else "Program executed successfully.\n")

    except Exception as e:
        output_area.insert(tk.END, f"Error: {str(e)}\n")

    output_area.config(state=tk.DISABLED)


# -----------------------------
# GUI Setup & Styling
# -----------------------------
root = tk.Tk()
root.title("Rakibs Compiler")
root.geometry("950x700")

# Dark Theme Color Palette
bg_color = "#1E1E1E"          # Main background
editor_bg = "#2D2D30"         # Text editor background
terminal_bg = "#000000"       # Terminal background
text_fg = "#D4D4D4"           # Main text color
terminal_fg = "#4AF626"       # Green terminal text
accent_color = "#0E639C"      # VS Code Blue for buttons
accent_hover = "#1177BB"      # Lighter blue for click state

root.configure(bg=bg_color)

# Fonts
ui_font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
code_font = tkfont.Font(family="Consolas", size=12)

# --- Top Header Frame ---
top_frame = tk.Frame(root, bg=bg_color)
top_frame.pack(fill=tk.X, padx=15, pady=(15, 5))

editor_label = tk.Label(top_frame, text="SOURCE CODE", bg=bg_color, fg="#858585", font=ui_font)
editor_label.pack(side=tk.LEFT)

run_button = tk.Button(top_frame, text="▶ Run Compiler", command=run_code, 
                       bg=accent_color, fg="white", font=ui_font,
                       relief=tk.FLAT, activebackground=accent_hover, activeforeground="white",
                       padx=20, pady=5, cursor="hand2")
run_button.pack(side=tk.RIGHT)

# --- Code Editor ---
editor = scrolledtext.ScrolledText(root, height=18, font=code_font,
                                   bg=editor_bg, fg=text_fg, insertbackground="white", # white cursor
                                   relief=tk.FLAT, borderwidth=0, padx=15, pady=15)
editor.pack(fill=tk.BOTH, expand=True, padx=15)

# --- Middle Header Frame ---
mid_frame = tk.Frame(root, bg=bg_color)
mid_frame.pack(fill=tk.X, padx=15, pady=(15, 5))

output_label = tk.Label(mid_frame, text="TERMINAL OUTPUT", bg=bg_color, fg="#858585", font=ui_font)
output_label.pack(side=tk.LEFT)

# --- Terminal Output Area ---
output_area = scrolledtext.ScrolledText(root, height=10, font=code_font,
                                        bg=terminal_bg, fg=terminal_fg, insertbackground="white",
                                        relief=tk.FLAT, borderwidth=0, padx=15, pady=15)
output_area.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
output_area.config(state=tk.DISABLED)

# -----------------------------
# Preloaded Example Program
# -----------------------------
example_code = """
"""

editor.insert(tk.END, example_code)

# Start GUI
root.mainloop()