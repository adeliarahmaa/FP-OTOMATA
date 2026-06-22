import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from collections import deque

class PDASimulator:
    def __init__(self, states, input_alphabet, stack_alphabet, start_state, accept_states, transitions):
        self.states = states
        self.input_alphabet = input_alphabet
        self.stack_alphabet = stack_alphabet
        self.start_state = start_state
        self.accept_states = accept_states
        self.transitions = transitions

    def simulate(self, input_string, initial_stack_symbol="Z"):
        queue = deque([(self.start_state, 0, [initial_stack_symbol], [])])
        visited = set()

        while queue:
            current_state, input_pos, stack, history = queue.popleft()
            
            stack_tuple = tuple(stack)
            visit_key = (current_state, input_pos, stack_tuple)
            if visit_key in visited: continue
            visited.add(visit_key)

            if input_pos == len(input_string) and current_state in self.accept_states:
                return True, history + [{"state": current_state, "remaining_input": "", "stack": stack, "transition": "ACCEPT"}]

            stack_top = stack[-1] if stack else "e"
            current_char = input_string[input_pos] if input_pos < len(input_string) else "e"

            for t in self.transitions:
                if t["current_state"] == current_state and \
                   (t["input_symbol"] == current_char or t["input_symbol"] == "e") and \
                   (t["stack_top"] == stack_top or t["stack_top"] == "e"):
                    
                    new_stack = stack.copy()
                    if t["stack_top"] != "e": new_stack.pop()
                    if t["push_string"] != "e":
                        for char in reversed(t["push_string"]): new_stack.append(char)
                    
                    new_input_pos = input_pos + 1 if t["input_symbol"] != "e" else input_pos
                    new_history = history + [{
                        "state": current_state, 
                        "remaining_input": input_string[input_pos:], 
                        "stack": stack.copy(),
                        "transition": f"({current_state}, {t['input_symbol']}, {t['stack_top']}) -> ({t['next_state']}, {t['push_string']})"
                    }]
                    queue.append((t["next_state"], new_input_pos, new_stack, new_history))
        return False, []

class PDAGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDA Simulator")
        self.root.geometry("1220x760")
        self.root.configure(bg="#f8fafc") # Background pastel terang
        
        self.build_ui()

    def build_ui(self):
        # Warna Pastel
        bg_color = "#f1f5f9"
        card_color = "#ffffff"
        accent_color = "#cbd5e1"
        btn_color = "#a5b4fc"
        
        main_frame = tk.Frame(self.root, bg=bg_color)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Panel Kiri
        left = tk.Frame(main_frame, bg=bg_color)
        left.pack(side="left", fill="y", padx=10)
        
        self.entries = {}
        for field in ["States", "Input Alphabet", "Stack Alphabet", "Start State", "Accept States", "Initial Stack Symbol", "Input String"]:
            tk.Label(left, text=field, bg=bg_color, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            ent = tk.Entry(left, width=40, relief="flat")
            ent.pack(pady=2, ipady=3)
            self.entries[field] = ent
            
        tk.Label(left, text="Transitions (q,a,Z -> q,Z)", bg=bg_color, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(10,0))
        self.trans_text = scrolledtext.ScrolledText(left, width=40, height=10, relief="flat")
        self.trans_text.pack()
        
        tk.Button(left, text="RUN SIMULATION", command=self.run_sim, bg=btn_color, fg="white", relief="flat", font=("Segoe UI", 10, "bold")).pack(fill="x", pady=15)
        
        # Panel Kanan
        right = tk.Frame(main_frame, bg=bg_color)
        right.pack(side="right", fill="both", expand=True, padx=10)
        
        self.log = scrolledtext.ScrolledText(right, width=60, height=30, relief="flat")
        self.log.pack(fill="both", expand=True)

    def run_sim(self):
        try:
            pda = PDASimulator(
                self.entries["States"].get().split(","),
                self.entries["Input Alphabet"].get().split(","),
                self.entries["Stack Alphabet"].get().split(","),
                self.entries["Start State"].get().strip(),
                self.entries["Accept States"].get().split(","),
                self.parse_trans(self.trans_text.get("1.0", tk.END))
            )
            success, hist = pda.simulate(self.entries["Input String"].get().strip(), self.entries["Initial Stack Symbol"].get().strip())
            
            self.log.delete("1.0", tk.END)
            if success:
                self.log.insert(tk.END, "--- ACCEPTED ---\n\n")
                for h in hist: self.log.insert(tk.END, f"{h}\n\n")
            else:
                self.log.insert(tk.END, "--- REJECTED ---\nNo valid path found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def parse_trans(self, text):
        res = []
        for line in text.strip().splitlines():
            if "->" not in line: continue
            l, r = line.split("->")
            l_parts, r_parts = [x.strip() for x in l.split(",")], [x.strip() for x in r.split(",")]
            res.append({"current_state": l_parts[0], "input_symbol": l_parts[1], "stack_top": l_parts[2], 
                        "next_state": r_parts[0], "push_string": r_parts[1]})
        return res

if __name__ == "__main__":
    root = tk.Tk()
    app = PDAGUI(root)
    root.mainloop()
