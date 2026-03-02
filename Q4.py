import tkinter as tk
from tkinter import ttk, messagebox

energy_sources = [
    {"type": "Solar",  "max_cap": 50, "hours": range(6, 18),  "cost": 1.0},
    {"type": "Hydro",  "max_cap": 40, "hours": range(0, 24),  "cost": 1.5},
    {"type": "Diesel", "max_cap": 60, "hours": range(17, 24), "cost": 3.0},
]

hourly_demand = {
    6:  {"A": 20, "B": 15, "C": 25},
    17: {"A": 30, "B": 35, "C": 40},
    22: {"A": 15, "B": 10, "C": 20},
}

def allocate():
    available = sorted([s for s in energy_sources if hour in s["hours"]], key=lambda x: x["cost"])
    cap = {s["type"]: s["max_cap"] for s in available}
    results = []
    for d, demand in demand.items():
        alloc = {"Solar": 0, "Hydro": 0, "Diesel": 0}
        left = demand
        for s in available:
            give = min(cap[s["type"]], left)
            alloc[s["type"]] += give
            cap[s["type"]] -= give
            left -= give
        total = sum(alloc.values())
        results.append((d, demand, alloc, total))
    return results

def run_optimization():
    for row in tree.get_children():
        tree.delete(row)

    total_cost = 0
    for hour, demands in sorted(hourly_demand.items()):
        available = sorted([s for s in energy_sources if hour in s["hours"]], key=lambda x: x["cost"])
        cap = {s["type"]: s["max_cap"] for s in available}

        for d, demand in demands.items():
            alloc = {"Solar": 0, "Hydro": 0, "Diesel": 0}
            left = demand
            for s in available:
                give = min(cap[s["type"]], left)
                alloc[s["type"]] += give
                cap[s["type"]] -= give
                left -= give
            total = sum(alloc.values())
            pct = round(total / demand * 100, 1)
            cost = alloc["Solar"]*1.0 + alloc["Hydro"]*1.5 + alloc["Diesel"]*3.0
            total_cost += cost

            breakdown = ", ".join(f"{k}:{v}kWh" for k, v in alloc.items() if v > 0)
            ok = "✅ Yes" if pct >= 90 else "❌ No"

            tag = "diesel" if alloc["Diesel"] > 0 else ("hydro" if alloc["Hydro"] > 0 else "solar")
            tree.insert("", "end", values=(
                f"{hour:02d}:00", d, demand, total, f"{pct}%", ok, breakdown
            ), tags=(tag,))

    cost_label.config(text=f"Total Cost: Rs. {total_cost:.2f}")

# ── Window ──────────────────────────────────────────────
root = tk.Tk()
root.title("Smart Grid Optimization (Nepal)")
root.geometry("950x620")
root.configure(bg="#1e2a3a")

# ── Header ──────────────────────────────────────────────
header = tk.Frame(root, bg="#1e2a3a", pady=12)
header.pack(fill="x")
tk.Label(header, text="Nepal Smart Grid Load Distribution",
         font=("Helvetica", 18, "bold"), fg="white", bg="#1e2a3a").pack()

# ── Input Tables Frame ───────────────────────────────────
input_frame = tk.Frame(root, bg="#2c3e50", padx=10, pady=8)
input_frame.pack(fill="x", padx=15, pady=(0, 8))

# Demand table
tk.Label(input_frame, text="INPUT HOURLY DEMAND (Hour, A, B, C)",
         font=("Helvetica", 9, "bold"), fg="#aad4f5", bg="#2c3e50").grid(row=0, column=0, sticky="w")

demand_cols = ("Hour", "District A", "District B", "District C", "Total")
dtree = ttk.Treeview(input_frame, columns=demand_cols, show="headings", height=3)
for col in demand_cols:
    dtree.heading(col, text=col)
    dtree.column(col, width=110, anchor="center")
for hour, d in sorted(hourly_demand.items()):
    dtree.insert("", "end", values=(f"Hour {hour}", d["A"], d["B"], d["C"], sum(d.values())))
dtree.grid(row=1, column=0, sticky="ew", pady=(2, 8))

# Source table
tk.Label(input_frame, text="ENERGY SOURCES (ID, Type, MaxCap, Hours, Cost)",
         font=("Helvetica", 9, "bold"), fg="#aad4f5", bg="#2c3e50").grid(row=2, column=0, sticky="w")

src_cols = ("ID", "Type", "Max (kWh)", "Hours", "Cost (Rs.)")
stree = ttk.Treeview(input_frame, columns=src_cols, show="headings", height=3)
for col in src_cols:
    stree.heading(col, text=col)
    stree.column(col, width=110, anchor="center")
src_data = [("S1","Solar",50,"6-18",1.0),("S2","Hydro",40,"0-24",1.5),("S3","Diesel",60,"17-23",3.0)]
for row in src_data:
    stree.insert("", "end", values=row)
stree.grid(row=3, column=0, sticky="ew", pady=(2, 0))

# ── Buttons ──────────────────────────────────────────────
btn_frame = tk.Frame(root, bg="#1e2a3a", pady=6)
btn_frame.pack()
tk.Button(btn_frame, text="LOAD DATA MODEL", bg="#3498db", fg="white",
          font=("Helvetica", 10, "bold"), padx=14, pady=5,
          command=lambda: messagebox.showinfo("Loaded", "Data model loaded successfully!")).pack(side="left", padx=8)
tk.Button(btn_frame, text="RUN OPTIMIZATION", bg="#27ae60", fg="white",
          font=("Helvetica", 10, "bold"), padx=14, pady=5,
          command=run_optimization).pack(side="left", padx=8)

# ── Results Table ─────────────────────────────────────────
tk.Label(root, text="TASK 5: OPTIMIZED RESULTS TABLE",
         font=("Helvetica", 10, "bold"), fg="#aad4f5", bg="#1e2a3a").pack(anchor="w", padx=15)

cols = ("Hour", "District", "Demand", "Actual", "% Fill", "OK?", "Source Breakdown")
tree = ttk.Treeview(root, columns=cols, show="headings", height=9)
for col in cols:
    tree.heading(col, text=col)
    w = 160 if col == "Source Breakdown" else 80
    tree.column(col, width=w, anchor="center")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background="#2c3e50", foreground="white",
                fieldbackground="#2c3e50", rowheight=24)
style.configure("Treeview.Heading", background="#1e2a3a", foreground="#aad4f5",
                font=("Helvetica", 9, "bold"))
tree.tag_configure("solar",  background="#1a4a2e")
tree.tag_configure("hydro",  background="#1a3a4a")
tree.tag_configure("diesel", background="#4a2a1a")

tree.pack(fill="x", padx=15, pady=4)

# ── Cost Label ────────────────────────────────────────────
cost_label = tk.Label(root, text="Total Cost: Rs. 0.00",
                      font=("Helvetica", 11, "bold"), fg="#f1c40f", bg="#1e2a3a")
cost_label.pack(pady=6)

root.mainloop()