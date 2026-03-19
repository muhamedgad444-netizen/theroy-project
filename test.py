import tkinter as tk
from tkinter import messagebox

# --- 1. THE CORE LOGIC ENGINE (THOMPSON CONSTRUCTION) ---
class State:
    def __init__(self, name):
        self.name = name
        self.transitions = {}          
        self.epsilon_transitions = []  

class NFA:
    def __init__(self, start, end):
        self.start = start
        self.end = end

class ThompsonEngine:
    def __init__(self):
        self.state_counter = 0

    def create_state(self):
        s = State(f"q{self.state_counter}")
        self.state_counter += 1
        return s

    def get_precedence(self, op):
        return {'*': 3, '+': 3, '.': 2, '|': 1}.get(op, 0)

    def format_regex(self, regex):
        res = ""
        for i in range(len(regex)):
            c1 = regex[i]
            res += c1
            if i + 1 < len(regex):
                c2 = regex[i+1]
                # Validates concatenation spots
                if c1 != '(' and c1 != '|' and c2 != ')' and c2 not in ['*', '|', '.', '+']:
                    res += '.'
        return res

    def infix_to_postfix(self, regex):
        output, stack = "", []
        formatted = self.format_regex(regex)
        for char in formatted:
            if char == '(': stack.append(char)
            elif char == ')':
                while stack and stack[-1] != '(': output += stack.pop()
                if stack: stack.pop()
            elif char in ['*', '|', '.', '+']:
                while stack and self.get_precedence(stack[-1]) >= self.get_precedence(char):
                    output += stack.pop()
                stack.append(char)
            else: output += char
        while stack: output += stack.pop()
        return output

    def build(self, regex):
        postfix = self.infix_to_postfix(regex)
        stack = []
        for char in postfix:
            if char == '.': # CONCATENATION
                n2, n1 = stack.pop(), stack.pop()
                n1.end.epsilon_transitions.append(n2.start)
                stack.append(NFA(n1.start, n2.end))
            elif char == '|': # ALTERNATION (OR)
                n2, n1 = stack.pop(), stack.pop()
                ns, ne = self.create_state(), self.create_state()
                ns.epsilon_transitions.extend([n1.start, n2.start])
                n1.end.epsilon_transitions.append(ne)
                n2.end.epsilon_transitions.append(ne)
                stack.append(NFA(ns, ne))
            elif char == '*': # KLEENE STAR (0 or more)
                n = stack.pop()
                ns, ne = self.create_state(), self.create_state()
                ns.epsilon_transitions.extend([n.start, ne])
                n.end.epsilon_transitions.extend([n.start, ne])
                stack.append(NFA(ns, ne))
            elif char == '+': # PLUS OPERATOR (1 or more)
                n = stack.pop()
                ns, ne = self.create_state(), self.create_state()
                ns.epsilon_transitions.append(n.start)
                n.end.epsilon_transitions.extend([n.start, ne])
                stack.append(NFA(ns, ne))
            else: # LITERAL CHARACTER
                s, e = self.create_state(), self.create_state()
                s.transitions[char] = [e]
                stack.append(NFA(s, e))
        return stack.pop()

# --- 2. THE VISUAL DASHBOARD (UI & TABLE) ---
class UltraNFA:
    def __init__(self, root):
        self.root = root
        self.root.title("NFA Architect Ultra | Mohamed Gad")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0f172a")
        self.engine = ThompsonEngine()

        # SIDEBAR: Metrics & Transition Table
        self.sidebar = tk.Frame(root, bg="#1e293b", width=320)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="NFA METRICS", font=("Arial", 12, "bold"), fg="#38bdf8", bg="#1e293b", pady=25).pack()
        self.start_lbl = self.create_side_lbl("Initial State: -")
        self.final_lbl = self.create_side_lbl("Final State: -")
        self.q_lbl = self.create_side_lbl("Total States (Q): -")
        self.alpha_lbl = self.create_side_lbl("Alphabet (Σ): []") 
        
        tk.Label(self.sidebar, text="TRANSITION TABLE", font=("Arial", 10, "bold"), fg="#94a3b8", bg="#1e293b", pady=15).pack()
        self.table_box = tk.Text(self.sidebar, height=25, bg="#0f172a", fg="#10b981", font=("Consolas", 10), padx=15, pady=15, borderwidth=0)
        self.table_box.pack(fill=tk.BOTH, padx=20, pady=5)
        
        tk.Label(self.sidebar, text="Mohamed Gad | 231000546", font=("Arial", 9, "italic"), fg="#475569", bg="#1e293b").pack(side=tk.BOTTOM, pady=20)

        # MAIN VIEW: Input & Canvas
        self.main = tk.Frame(root, bg="#0f172a", padx=40)
        self.main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(self.main, text="Thompson Construction Engine", font=("Arial", 26, "bold"), fg="white", bg="#0f172a", pady=25).pack(anchor="w")

        input_card = tk.Frame(self.main, bg="#1e293b", padx=20, pady=15)
        input_card.pack(fill=tk.X, pady=10)
        
        self.entry = tk.Entry(input_card, font=("Consolas", 16), bg="#0f172a", fg="white", borderwidth=0, insertbackground="white")
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.entry.insert(0, "(a|b)*bb")

        tk.Button(input_card, text="GENERATE NFA", command=self.run, bg="#0ea5e9", fg="white", font=("Arial", 10, "bold"), padx=20, relief=tk.FLAT).pack(side=tk.RIGHT)

        # SCROLLABLE CANVAS SYSTEM
        self.canv_frame = tk.Frame(self.main, bg="#111827")
        self.canv_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        self.canvas = tk.Canvas(self.canv_frame, bg="#111827", highlightthickness=1, highlightbackground="#334155")
        
        # LINKING SCROLLBARS
        self.v_bar = tk.Scrollbar(self.canv_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.h_bar = tk.Scrollbar(self.canv_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self.h_bar.set, yscrollcommand=self.v_bar.set)
        
        self.v_bar.pack(side=tk.RIGHT, fill=tk.Y)
        self.h_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def create_side_lbl(self, text):
        lbl = tk.Label(self.sidebar, text=text, font=("Arial", 10), fg="#cbd5e1", bg="#1e293b", anchor="w", padx=25, pady=6)
        lbl.pack(fill=tk.X)
        return lbl

    def run(self):
        regex = self.entry.get()
        if not regex: return
        self.engine.state_counter = 0
        try:
            nfa = self.engine.build(regex)
            self.draw(nfa)
            self.update_sidebar(nfa)
        except Exception:
            messagebox.showerror("Error", "Check your Regular Expression syntax.")

    def update_sidebar(self, nfa):
        states, alphabet, table_text = set(), set(), ""
        visited, queue = set(), [nfa.start]
        while queue:
            curr = queue.pop(0)
            if curr not in visited:
                visited.add(curr)
                states.add(curr.name)
                # Process Literal Transitions
                for char, targets in sorted(curr.transitions.items()):
                    alphabet.add(char)
                    for t in targets:
                        table_text += f"{curr.name} --({char})--> {t.name}\n"
                        queue.append(t)
                # Process Epsilon Transitions
                for e in curr.epsilon_transitions:
                    table_text += f"{curr.name} --(ε)--> {e.name}\n"
                    queue.append(e)

        self.start_lbl.config(text=f"Initial State: {nfa.start.name}", fg="#38bdf8")
        self.final_lbl.config(text=f"Final State: {nfa.end.name}", fg="#10b981")
        self.q_lbl.config(text=f"Total States (Q): {len(states)}")
        self.alpha_lbl.config(text=f"Alphabet (Σ): {sorted(list(alphabet))}")
        self.table_box.delete("1.0", tk.END)
        self.table_box.insert(tk.END, table_text)

    def draw(self, nfa):
        self.canvas.delete("all")
        levels, queue = {}, [(nfa.start, 0)]
        while queue:
            node, lv = queue.pop(0)
            if node not in levels:
                levels[node] = lv
                # CORRECTED Logic (Fixes image_05061e SyntaxError)
                for sts in node.transitions.values():
                    for s in sts: queue.append((s, lv+1))
                for s in node.epsilon_transitions:
                    queue.append((s, lv+1))

        # Update Scrollable Area Dynamically
        max_lv = max(levels.values()) if levels else 0
        self.canvas.config(scrollregion=(0, 0, (max_lv + 2) * 160, 1200))

        coords, lv_counts = {}, {}
        for node, lv in levels.items():
            count = lv_counts.get(lv, 0)
            coords[node] = (100 + (lv * 150), 300 + (count * 120))
            lv_counts[lv] = count + 1

        # Drawing Connections
        for node, (nx, ny) in coords.items():
            for char, sts in node.transitions.items():
                for s in sts:
                    sx, sy = coords[s]
                    self.canvas.create_line(nx, ny, sx, sy, arrow=tk.LAST, fill="#f43f5e", width=2)
                    self.canvas.create_text((nx+sx)/2, (ny+sy)/2 - 15, text=char, fill="#f43f5e", font=("Arial", 10, "bold"))
            for s in node.epsilon_transitions:
                sx, sy = coords[s]
                self.canvas.create_line(nx, ny, sx, sy, arrow=tk.LAST, fill="#38bdf8", dash=(5,3))
                self.canvas.create_text((nx+sx)/2, (ny+sy)/2 - 15, text="ε", fill="#38bdf8")

        # Drawing Nodes
        for node, (nx, ny) in coords.items():
            is_final = (node == nfa.end)
            bg = "#064e3b" if is_final else "#1e293b"
            self.canvas.create_oval(nx-22, ny-22, nx+22, ny+22, fill=bg, outline="#38bdf8", width=2)
            if is_final:
                self.canvas.create_oval(nx-26, ny-26, nx+26, ny+26, outline="#10b981", width=1)
            self.canvas.create_text(nx, ny, text=node.name, fill="white", font=("Arial", 9, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    app = UltraNFA(root)
    root.mainloop()