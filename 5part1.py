import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import math, random, itertools, time

# Dataset
SPOTS = [
    {"name": "Pashupatinath Temple",    "lat": 27.7104, "lon": 85.3488, "fee": 100, "open": "06:00", "close": "18:00", "tags": ["culture","religious"],  "hrs": 1.5},
    {"name": "Swayambhunath Stupa",     "lat": 27.7149, "lon": 85.2906, "fee": 200, "open": "07:00", "close": "17:00", "tags": ["culture","heritage"],   "hrs": 1.5},
    {"name": "Garden of Dreams",        "lat": 27.7125, "lon": 85.3170, "fee": 150, "open": "09:00", "close": "21:00", "tags": ["nature","relaxation"],  "hrs": 1.0},
    {"name": "Chandragiri Hills",       "lat": 27.6616, "lon": 85.2458, "fee": 700, "open": "09:00", "close": "17:00", "tags": ["nature","adventure"],   "hrs": 3.0},
    {"name": "Kathmandu Durbar Square", "lat": 27.7048, "lon": 85.3076, "fee": 100, "open": "10:00", "close": "17:00", "tags": ["culture","heritage"],   "hrs": 2.0},
]
TAGS = ["culture", "nature", "religious", "heritage", "adventure", "relaxation"]

def t2m(t):
    h, m = map(int, t.split(":")); return h * 60 + m

def m2t(m):
    return f"{int(m//60):02d}:{int(m%60):02d}"

def travel(a, b):
    return math.sqrt((a["lat"]-b["lat"])**2 + (a["lon"]-b["lon"])**2) * 111 / 30

def score(s, tags):
    match = len([t for t in s["tags"] if t in tags]) if tags else 1
    return match * 100 / (s["fee"] + 1)

# Greedy
def greedy(cands, budget, max_hrs, start, tags):
    rem, sel, cost, used, cur, ct = list(cands), [], 0, 0, None, start
    while rem:
        best, bs, bi = None, -1, -1
        for i, s in enumerate(rem):
            tr = travel(cur, s) if cur else 0
            vs = max(ct + tr*60, t2m(s["open"]))
            if vs + s["hrs"]*60 > t2m(s["close"]): continue
            if used + tr + s["hrs"] > max_hrs: continue
            if cost + s["fee"] > budget: continue
            sc = score(s, tags)
            if sc > bs: best, bs, bi = s, sc, i
        if not best: break
        tr = travel(cur, best) if cur else 0
        vs = max(ct + tr*60, t2m(best["open"]))
        sel.append({"spot": best, "tr": tr, "vs": vs, "reason": f"Greedy: score {bs:.3f}"})
        ct = vs + best["hrs"]*60; used += tr + best["hrs"]; cost += best["fee"]; cur = best; rem.pop(bi)
    return sel

# Simulated Annealing
def sim_anneal(cands, budget, max_hrs, start, tags):
    def evaluate(order):
        cost = elapsed = sc = 0; prev = None; ct = start
        for s in order:
            tr = travel(prev, s) if prev else 0
            vs = max(ct + tr*60, t2m(s["open"]))
            if vs + s["hrs"]*60 > t2m(s["close"]): return -1
            elapsed += tr + s["hrs"]; cost += s["fee"]
            if elapsed > max_hrs or cost > budget: return -1
            sc += score(s, tags); ct = vs + s["hrs"]*60; prev = s
        return sc

    best, bs, cur, T = [], 0, list(cands), 10.0
    random.shuffle(cur)
    for _ in range(600):
        nxt = list(cur)
        if len(nxt) >= 2:
            i, j = random.sample(range(len(nxt)), 2); nxt[i], nxt[j] = nxt[j], nxt[i]
        for l in range(len(nxt), 0, -1):
            sc = evaluate(nxt[:l])
            if sc > bs or (sc >= 0 and random.random() < math.exp((sc-bs)/max(T,1e-9))):
                best, bs = nxt[:l], max(bs, sc)
        T *= 0.95

    result, prev, ct = [], None, start
    for s in best:
        tr = travel(prev, s) if prev else 0
        vs = max(ct + tr*60, t2m(s["open"]))
        result.append({"spot": s, "tr": tr, "vs": vs, "reason": "Simulated Annealing"})
        ct = vs + s["hrs"]*60; prev = s
    return result

# Genetic Algorithm
def genetic(cands, budget, max_hrs, start, tags):
    def fitness(order):
        cost = elapsed = sc = 0; prev = None; ct = start
        for s in order:
            tr = travel(prev, s) if prev else 0
            vs = max(ct + tr*60, t2m(s["open"]))
            if vs + s["hrs"]*60 > t2m(s["close"]): return -1
            elapsed += tr + s["hrs"]; cost += s["fee"]
            if elapsed > max_hrs or cost > budget: return -1
            sc += score(s, tags); ct = vs + s["hrs"]*60; prev = s
        return sc

    def best_sub(p):
        b, bf = [], 0
        for l in range(len(p), 0, -1):
            f = fitness(p[:l])
            if f > bf: bf, b = f, p[:l]
        return b, bf

    pop = [random.sample(cands, len(cands)) for _ in range(30)]
    bg, bv = [], 0
    for _ in range(80):
        for p in pop:
            sub, f = best_sub(p)
            if f > bv: bv, bg = f, sub
        pop.sort(key=lambda p: best_sub(p)[1], reverse=True)
        survivors = pop[:10]; nxt = list(survivors)
        while len(nxt) < 30:
            p1, p2 = random.choice(survivors), random.choice(survivors)
            pt = random.randint(1, max(1, len(p1)-1))
            child = list(p1[:pt]) + [g for g in p2 if g not in p1[:pt]]
            if len(child) >= 2:
                i, j = random.sample(range(len(child)), 2); child[i], child[j] = child[j], child[i]
            nxt.append(child)
        pop = nxt

    result, prev, ct = [], None, start
    for s in bg:
        tr = travel(prev, s) if prev else 0
        vs = max(ct + tr*60, t2m(s["open"]))
        result.append({"spot": s, "tr": tr, "vs": vs, "reason": "Genetic Algorithm"})
        ct = vs + s["hrs"]*60; prev = s
    return result

# Brute Force
def brute_force(spots, budget, max_hrs, start, tags):
    best, bs = [], -1
    for l in range(len(spots), 0, -1):
        for perm in itertools.permutations(spots, l):
            cost = elapsed = sc = 0; prev = None; ct = start; ok = True
            for s in perm:
                tr = travel(prev, s) if prev else 0
                vs = max(ct + tr*60, t2m(s["open"]))
                if vs + s["hrs"]*60 > t2m(s["close"]): ok = False; break
                elapsed += tr + s["hrs"]; cost += s["fee"]
                if elapsed > max_hrs or cost > budget: ok = False; break
                sc += score(s, tags); ct = vs + s["hrs"]*60; prev = s
            if ok and sc > bs: bs, best = sc, list(perm)
    return best, bs


class App:
    def __init__(self, root):
        self.root = root
        root.title("Tourist Spot Optimizer")
        root.geometry("980x750")
        self.result = []
        self.time_v   = tk.StringVar(value="6")
        self.budget_v = tk.StringVar(value="500")
        self.start_v  = tk.StringVar(value="09:00")
        self.algo_v   = tk.StringVar(value="greedy")
        self.tag_vars = {t: tk.BooleanVar(value=t in ["culture","nature"]) for t in TAGS}
        self._build()

    def _build(self):
        # Input panel
        frm = tk.LabelFrame(self.root, text="Preferences", padx=6, pady=4)
        frm.pack(fill="x", padx=8, pady=6)

        r1 = tk.Frame(frm); r1.pack(fill="x")
        for lbl, var, w in [("Time (h):", self.time_v, 4),
                             ("Budget (NPR):", self.budget_v, 7),
                             ("Start (HH:MM):", self.start_v, 6)]:
            tk.Label(r1, text=lbl).pack(side="left", padx=(8,2))
            tk.Entry(r1, textvariable=var, width=w).pack(side="left")

        tk.Label(r1, text="Algorithm:").pack(side="left", padx=(12,2))
        ttk.Combobox(r1, textvariable=self.algo_v,
                     values=["greedy","simulated_annealing","genetic"],
                     width=19, state="readonly").pack(side="left")
        tk.Button(r1, text="Run", command=self.run,
                  bg="#1565c0", fg="white", width=8).pack(side="left", padx=12)

        r2 = tk.Frame(frm); r2.pack(fill="x", pady=(4,0))
        tk.Label(r2, text="Interests:").pack(side="left", padx=(8,4))
        for t in TAGS:
            tk.Checkbutton(r2, text=t.capitalize(), variable=self.tag_vars[t]).pack(side="left", padx=2)

        # Top output: itinerary (left) + map (right)
        top_out = tk.Frame(self.root)
        top_out.pack(fill="both", expand=True, padx=8, pady=(0,4))

        left = tk.LabelFrame(top_out, text="Itinerary")
        left.pack(side="left", fill="both", expand=True, padx=(0,4))
        self.itin = scrolledtext.ScrolledText(left, font=("Courier",10), state="disabled", width=38)
        self.itin.pack(fill="both", expand=True)

        right = tk.LabelFrame(top_out, text="Map")
        right.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(right, bg="white")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _: self._draw_map())

        # Bottom output: brute-force comparison
        bot = tk.LabelFrame(self.root, text="Brute-Force Comparison", padx=6, pady=4)
        bot.pack(fill="x", padx=8, pady=(0,8))
        self.cmp = scrolledtext.ScrolledText(bot, font=("Courier",10), state="disabled", height=7)
        self.cmp.pack(fill="x")

        self._write(self.itin, "Fill preferences and click Run.\n")
        self._write(self.cmp,  "Brute-force comparison will appear here after Run.\n")

    def run(self):
        try:
            hrs    = float(self.time_v.get())
            budget = int(self.budget_v.get())
            start  = t2m(self.start_v.get().strip())
        except Exception:
            messagebox.showerror("Error", "Check inputs. Start format: HH:MM"); return

        tags  = [t for t, v in self.tag_vars.items() if v.get()]
        cands = [s for s in SPOTS if not tags or any(t in tags for t in s["tags"])]
        if not cands:
            messagebox.showinfo("No matches", "No spots match selected tags."); return

        self.root.config(cursor="watch"); self.root.update()

        algo = self.algo_v.get()
        t0 = time.perf_counter()
        if   algo == "greedy":              result = greedy(cands, budget, hrs, start, tags)
        elif algo == "simulated_annealing": result = sim_anneal(cands, budget, hrs, start, tags)
        else:                               result = genetic(cands, budget, hrs, start, tags)
        h_time = time.perf_counter() - t0

        t1 = time.perf_counter()
        bf_spots, bf_score = brute_force(SPOTS, budget, hrs, start, tags)
        bf_time = time.perf_counter() - t1

        self.root.config(cursor="")
        self.result = result
        self._show_itin(result, algo, budget)
        self._draw_map()
        self._show_cmp(result, bf_spots, algo, budget, h_time, bf_time)

    def _show_itin(self, result, algo, budget):
        if not result:
            self._write(self.itin, "No spots fit. Try more time/budget/tags.\n"); return

        total_cost = total_time = 0
        lines = [f"Algorithm : {algo}", "="*40]
        for i, r in enumerate(result):
            s  = r["spot"]
            ve = m2t(r["vs"] + int(s["hrs"]*60))
            tr = f"{r['tr']*60:.0f} min travel" if r["tr"] > 0 else "start"
            lines += [
                f"\n{i+1}. {s['name']}",
                f"   {m2t(r['vs'])} - {ve}  ({tr})",
                f"   Fee : NPR {s['fee']}",
                f"   Tags: {', '.join(s['tags'])}",
                f"   [{r['reason']}]",
            ]
            total_cost += s["fee"]; total_time += s["hrs"] + r["tr"]

        lines += [
            "\n" + "-"*40,
            f"Spots  : {len(result)}",
            f"Cost   : NPR {total_cost}  (left: NPR {budget-total_cost})",
            f"Time   : {total_time:.2f} h",
        ]
        self._write(self.itin, "\n".join(lines))

    def _draw_map(self):
        c = self.canvas; c.delete("all")
        W, H = c.winfo_width(), c.winfo_height()
        if W < 20: return
        if not self.result:
            c.create_text(W//2, H//2, text="Run to see map.", fill="gray"); return

        lats = [s["lat"] for s in SPOTS]; lons = [s["lon"] for s in SPOTS]
        mnla, mxla = min(lats)-0.012, max(lats)+0.012
        mnlo, mxlo = min(lons)-0.012, max(lons)+0.012
        M = 40

        def xy(lat, lon):
            return (M + (lon-mnlo)/(mxlo-mnlo)*(W-2*M),
                    M + (mxla-lat)/(mxla-mnla)*(H-2*M))

        vis = [r["spot"]["name"] for r in self.result]

        for s in SPOTS:
            if s["name"] not in vis:
                x, y = xy(s["lat"], s["lon"])
                c.create_oval(x-5,y-5,x+5,y+5, fill="#ccc", outline="#999")
                c.create_text(x, y-12, text=s["name"][:14], font=("Arial",7), fill="#aaa")

        if len(self.result) > 1:
            pts = [v for r in self.result for v in xy(r["spot"]["lat"], r["spot"]["lon"])]
            c.create_line(*pts, fill="#1565c0", width=2, dash=(6,3))

        for i, r in enumerate(self.result):
            s = r["spot"]; x, y = xy(s["lat"], s["lon"])
            c.create_oval(x-9,y-9,x+9,y+9, fill="#1565c0", outline="white", width=2)
            c.create_text(x, y, text=str(i+1), font=("Arial",8,"bold"), fill="white")
            anc = "w" if x < W/2 else "e"
            lx  = x+13 if x < W/2 else x-13
            c.create_text(lx, y-7, text=s["name"], font=("Arial",8,"bold"), fill="#111", anchor=anc)
            ve = m2t(r["vs"] + int(s["hrs"]*60))
            c.create_text(lx, y+7, text=f"{m2t(r['vs'])}-{ve}", font=("Arial",7), fill="#555", anchor=anc)

    def _show_cmp(self, hres, bf, algo, budget, h_time, bf_time):
        hc    = sum(r["spot"]["fee"] for r in hres)
        htime = sum(r["spot"]["hrs"] + r["tr"] for r in hres)
        bc    = sum(s["fee"] for s in bf)
        btime = sum(s["hrs"] for s in bf)

        lines = [
            f"{'Metric':<22} {'Heuristic ('+algo+')':^22} {'Brute-Force (Optimal)':^22}",
            "-"*68,
            f"{'Spots visited':<22} {len(hres):^22} {len(bf):^22}",
            f"{'Total cost (NPR)':<22} {hc:^22} {bc:^22}",
            f"{'Total time (h)':<22} {htime:^22.2f} {btime:^22.2f}",
            f"{'Compute time (s)':<22} {h_time:^22.5f} {bf_time:^22.5f}",
            f"{'Complexity':<22} {'O(n^2)':^22} {'O(n!)':^22}",
            "-"*68,
            f"Brute-force checks all {math.factorial(len(SPOTS))} permutations — guaranteed optimal but slow.",
            f"Heuristic ({algo}) is much faster and gives a near-optimal result.",
        ]
        self._write(self.cmp, "\n".join(lines))

    def _write(self, w, text):
        w.config(state="normal"); w.delete("1.0","end"); w.insert("end", text); w.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()