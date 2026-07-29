# -*- coding: utf-8 -*-
"""
RPG Low-Poly Civilization Game - 0 A.D. Inspired Edition
Created by Jules.
Un juego RPG completo en Python con Tkinter que combina combate, exploración,
construcción de civilización, cría de animales, profesiones y economía.
Permite control del personaje en mapa mediante WASD/Flechas, selección con mouse,
y gráficos detallados de inspiración clásica/antigua de 0 A.D.
"""

import sys
import random
import math
import tkinter as tk
from tkinter import messagebox, ttk

# Set font family based on system
FONT_FAMILY = "Helvetica" if sys.platform != "win32" else "Segoe UI"

# Base Stats & Details
CLASSES_INFO = {
    "Guerrero": {
        "hp": 120, "mp": 30, "str": 15, "agi": 8, "int": 5,
        "skills": ["Golpe de Escudo", "Ira del Dragón"],
        "desc": "Fuerte y resistente. Especialista en combate físico y defensa pesada. Inspirado en Hoplitas."
    },
    "Mago": {
        "hp": 80, "mp": 100, "str": 5, "agi": 8, "int": 18,
        "skills": ["Bola de Fuego", "Curación Arcana"],
        "desc": "Dominador de los elementos. Gran poder destructivo y magia curativa. Sacerdote Místico."
    },
    "Ladrón": {
        "hp": 95, "mp": 50, "str": 9, "agi": 18, "int": 8,
        "skills": ["Puñalada Rápida", "Humo de Evasión"],
        "desc": "Ágil y astuto. Alta probabilidad de crítico, evasión y oro adicional. Hostigador Ágil."
    }
}

REALMS_INFO = {
    "Bosque de los Susurros": {
        "level": 1,
        "monsters": ["Slime Verde", "Duendecillo", "Lobo Salvaje"],
        "color": "#2d6a4f",
        "bg": "#1b4332"
    },
    "Desierto Calcinado": {
        "level": 5,
        "monsters": ["Escarabajo de Arena", "Nómada Renegado", "Cobra Gigante"],
        "color": "#d97706",
        "bg": "#78350f"
    },
    "Gruta Mística": {
        "level": 10,
        "monsters": ["Murciélago Espectral", "Gárgola de Piedra", "Golem de Cristal"],
        "color": "#4d7c0f",
        "bg": "#3f6212"
    },
    "Cumbre Celestial": {
        "level": 15,
        "monsters": ["Grifo Dorado", "Elemental de Tormenta", "Dragón Ancestral"],
        "color": "#1d4ed8",
        "bg": "#1e3a8a"
    }
}

BUILDINGS_TYPES = {
    "Casa": {"wood": 40, "stone": 20, "gold": 100, "desc": "Casa de estilo romano. Incrementa la población y genera Oro pasivo (+10 / turno)."},
    "Granja": {"wood": 30, "stone": 15, "gold": 80, "desc": "Campos de cultivo con espantapájaros. Permite cultivar Trigo para comida."},
    "Corral": {"wood": 50, "stone": 25, "gold": 120, "desc": "Corral de piedra y postes de madera para criar animales diversos."},
    "Taller": {"wood": 60, "stone": 40, "gold": 150, "desc": "Forja antigua con yunque y chimenea. Produce Materiales (+2 / turno)."}
}

ANIMAL_TYPES = {
    "Gallina": {"cost": 40, "color": "#f1f5f9", "feed_cost": 1, "product": "Huevo", "gain": 15},
    "Oveja": {"cost": 75, "color": "#e2e8f0", "feed_cost": 2, "product": "Lana", "gain": 30},
    "Cerdo": {"cost": 110, "color": "#fbcfe8", "feed_cost": 3, "product": "Trufa", "gain": 50},
    "Vaca": {"cost": 160, "color": "#b45309", "feed_cost": 4, "product": "Leche", "gain": 75}
}

ITEMS_PRICE = {
    "Poción de Vida": {"buy": 25, "sell": 12},
    "Poción de Maná": {"buy": 25, "sell": 12},
    "Trigo": {"buy": 5, "sell": 2},
    "Hierbas": {"buy": 8, "sell": 4},
    "Lana": {"buy": 40, "sell": 25},
    "Huevo": {"buy": 20, "sell": 10},
    "Leche": {"buy": 80, "sell": 50},
    "Trufa": {"buy": 100, "sell": 65},
    "Materiales": {"buy": 30, "sell": 15}
}


class Character:
    def __init__(self, name, char_class):
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.stat_points = 0

        # Continuous map position (starts at grid cell (0,0) center)
        self.px = 37.5
        self.py = 37.5

        # Class attributes
        info = CLASSES_INFO[char_class]
        self.max_hp = info["hp"]
        self.hp = info["hp"]
        self.max_mp = info["mp"]
        self.mp = info["mp"]
        self.strength = info["str"]
        self.agility = info["agi"]
        self.intelligence = info["int"]

        # Resources
        self.gold = 350
        self.wood = 80
        self.stone = 50
        self.food = 30
        self.materials = 15

        # Inventory
        self.inventory = {
            "Poción de Vida": 3,
            "Poción de Maná": 2,
            "Trigo": 5,
            "Hierbas": 5,
        }

        # Jobs
        self.jobs = {
            "Minero": {"level": 1, "xp": 0, "xp_needed": 100},
            "Alquimista": {"level": 1, "xp": 0, "xp_needed": 100},
            "Granjero": {"level": 1, "xp": 0, "xp_needed": 100},
            "Cazador": {"level": 1, "xp": 0, "xp_needed": 100}
        }

    def add_xp(self, amount):
        self.xp += amount
        log_msgs = []
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = int(self.xp_to_next * 1.5)
            self.stat_points += 3
            self.max_hp += 15
            self.hp = self.max_hp
            self.max_mp += 10
            self.mp = self.max_mp
            log_msgs.append(f"¡FELICIDADES! Has subido al Nivel {self.level}. Tienes +3 puntos de atributo disponibles.")
        return log_msgs

    def gain_job_xp(self, job_name, amount):
        job = self.jobs[job_name]
        job["xp"] += amount
        leveled_up = False
        while job["xp"] >= job["xp_needed"]:
            job["xp"] -= job["xp_needed"]
            job["level"] += 1
            job["xp_needed"] = int(job["xp_needed"] * 1.4)
            leveled_up = True
        return leveled_up


class Monster:
    def __init__(self, name, level):
        self.name = name
        self.level = level
        self.max_hp = 50 + (level * 15)
        self.hp = self.max_hp
        self.attack = 8 + (level * 3)
        self.gold_reward = 25 + (level * 8)
        self.xp_reward = 35 + (level * 10)


class Building:
    def __init__(self, b_type, r, c):
        self.type = b_type  # 'Casa', 'Granja', 'Corral', 'Taller'
        self.r = r
        self.c = c
        self.level = 1
        costs = BUILDINGS_TYPES[b_type]
        self.cost_wood = costs["wood"]
        self.cost_stone = costs["stone"]
        self.cost_gold = costs["gold"]
        self.production_time = 0
        self.ready_to_harvest = False

    def upgrade_costs(self):
        return {
            "wood": int(self.cost_wood * 0.8 * (self.level + 1)),
            "stone": int(self.cost_stone * 0.8 * (self.level + 1)),
            "gold": int(self.cost_gold * 0.8 * (self.level + 1))
        }


class Animal:
    def __init__(self, species, color, feed_cost, product, gain):
        self.species = species
        self.color = color
        self.hunger = 50
        self.happiness = 50
        self.growth = 0
        self.feed_cost = feed_cost
        self.product = product
        self.gain = gain
        self.product_ready = False


class GameEngine:
    def __init__(self):
        self.player = None
        self.buildings = []
        self.animals = []
        self.logs = ["¡Bienvenido a tu nuevo reino! Controla tu personaje con WASD y el ratón."]
        self.turn = 1

    def log(self, text):
        self.logs.append(text)
        if len(self.logs) > 100:
            self.logs.pop(0)

    def create_character(self, name, char_class):
        self.player = Character(name, char_class)
        self.log(f"Héroe {name} ({char_class}) reclutado de las legiones.")


class GameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("0 A.D. Civilization RPG")
        self.root.geometry("1120x760")
        self.root.minsize(1050, 710)

        self.engine = GameEngine()

        # RTS 0 A.D. Earthy Palette Dark Theme
        self.bg_color = "#12110f"        # Near black, volcanic ash
        self.card_color = "#1e1b18"      # Earthy clay/wood dark brown
        self.accent_color = "#d97706"    # Imperial Roman Gold/Bronze
        self.text_color = "#f4f4f5"      # Stone white
        self.secondary_text = "#a1a1aa"  # Cool iron grey
        self.success_color = "#15803d"   # Forest laurel green
        self.danger_color = "#b91c1c"    # Roman centurion crimson
        self.gold_color = "#eab308"      # Bright brass gold

        self.root.configure(bg=self.bg_color)

        # Apply Custom Styles
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=self.card_color, foreground=self.secondary_text,
                             font=(FONT_FAMILY, 10, "bold"), padding=[15, 6], borderwidth=0)
        self.style.map("TNotebook.Tab", background=[("selected", self.accent_color)],
                       foreground=[("selected", "#ffffff")])

        self.style.configure("TFrame", background=self.bg_color)
        self.style.configure("Card.TFrame", background=self.card_color, relief="flat", borderwidth=0)

        self.style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=(FONT_FAMILY, 10))
        self.style.configure("Title.TLabel", background=self.bg_color, foreground=self.accent_color, font=(FONT_FAMILY, 16, "bold"))
        self.style.configure("CardTitle.TLabel", background=self.card_color, foreground=self.text_color, font=(FONT_FAMILY, 12, "bold"))
        self.style.configure("CardDesc.TLabel", background=self.card_color, foreground=self.secondary_text, font=(FONT_FAMILY, 9))

        self.style.configure("TButton", background=self.accent_color, foreground="#ffffff", borderwidth=0,
                             font=(FONT_FAMILY, 10, "bold"), padding=[10, 5])
        self.style.map("TButton", background=[("active", "#b45309"), ("disabled", "#2d2a26")])

        self.style.configure("Success.TButton", background=self.success_color, foreground="#ffffff")
        self.style.map("Success.TButton", background=[("active", "#166534")])
        self.style.configure("Danger.TButton", background=self.danger_color, foreground="#ffffff")
        self.style.map("Danger.TButton", background=[("active", "#991b1b")])
        self.style.configure("Gold.TButton", background=self.gold_color, foreground="#12110f")
        self.style.map("Gold.TButton", background=[("active", "#ca8a04")])

        # Interactive selections
        self.selected_object = None  # Ref to current selected building or animal
        self.blueprint_group = tk.StringVar(value="")

        self.show_character_selection()

    def show_character_selection(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True, fill="both")

        title_lbl = ttk.Label(frame, text="🏛️ 0 A.D. EMPIRE ADVENTURE 🏛️", style="Title.TLabel", font=(FONT_FAMILY, 24, "bold"))
        title_lbl.pack(pady=20)

        subtitle_lbl = ttk.Label(frame, text="Recluta un Héroe para gobernar las provincias y fundar una civilización eterna.", font=(FONT_FAMILY, 12), foreground=self.secondary_text)
        subtitle_lbl.pack(pady=5)

        name_frame = ttk.Frame(frame)
        name_frame.pack(pady=15)
        ttk.Label(name_frame, text="Nombre de tu Legado: ", font=(FONT_FAMILY, 12, "bold")).pack(side="left", padx=5)
        self.name_entry = tk.Entry(name_frame, font=(FONT_FAMILY, 12), width=20, bg=self.card_color, fg=self.text_color, insertbackground=self.text_color, relief="flat")
        self.name_entry.insert(0, "Decimus")
        self.name_entry.pack(side="left", padx=5)

        cards_frame = ttk.Frame(frame)
        cards_frame.pack(pady=20, fill="x", padx=40)

        self.selected_class = tk.StringVar(value="Guerrero")

        for cls_name, info in CLASSES_INFO.items():
            card = ttk.Frame(cards_frame, style="Card.TFrame", padding=15, relief="solid", borderwidth=1)
            card.pack(side="left", expand=True, fill="both", padx=10)

            ttk.Label(card, text=cls_name, style="CardTitle.TLabel", font=(FONT_FAMILY, 14, "bold"), background=self.card_color).pack(anchor="w", pady=5)
            ttk.Label(card, text=info["desc"], style="CardDesc.TLabel", wraplength=220, background=self.card_color).pack(anchor="w", pady=5)

            stats_text = f"HP: {info['hp']}   MP: {info['mp']}\nFuerza: {info['str']}   Agilidad: {info['agi']}   Inteligencia: {info['int']}"
            ttk.Label(card, text=stats_text, font=(FONT_FAMILY, 9), foreground=self.accent_color, background=self.card_color).pack(anchor="w", pady=5)

            skills_preview = "Habilidades: " + ", ".join(info["skills"])
            ttk.Label(card, text=skills_preview, font=(FONT_FAMILY, 9, "italic"), foreground=self.success_color, background=self.card_color).pack(anchor="w", pady=5)

            rb = tk.Radiobutton(card, text="Seleccionar", variable=self.selected_class, value=cls_name,
                                font=(FONT_FAMILY, 10, "bold"), bg=self.card_color, fg=self.accent_color,
                                activebackground=self.card_color, activeforeground=self.text_color, selectcolor=self.bg_color)
            rb.pack(pady=10)

        start_btn = ttk.Button(frame, text="FUNDAR IMPERIO", style="Success.TButton", command=self.on_start_adventure, padding=[30, 10])
        start_btn.pack(pady=30)

    def on_start_adventure(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Falta Nombre", "Debes nombrar a tu Héroe.")
            return

        self.engine.create_character(name, self.selected_class.get())
        self.setup_main_game_interface()

    def setup_main_game_interface(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        left_panel = ttk.Frame(self.root, padding=10, style="Card.TFrame", width=280)
        left_panel.pack(side="left", fill="both", padx=5, pady=5)
        left_panel.pack_propagate(False)

        self.avatar_canvas = tk.Canvas(left_panel, width=80, height=80, bg=self.card_color, highlightthickness=0)
        self.avatar_canvas.pack(pady=10)
        self.draw_lowpoly_avatar()

        self.name_lbl = ttk.Label(left_panel, text="", font=(FONT_FAMILY, 14, "bold"), background=self.card_color)
        self.name_lbl.pack()
        self.class_lbl = ttk.Label(left_panel, text="", font=(FONT_FAMILY, 10, "italic"), foreground=self.secondary_text, background=self.card_color)
        self.class_lbl.pack()

        ttk.Separator(left_panel, orient="horizontal").pack(fill="x", pady=10)

        stats_frame = ttk.Frame(left_panel, style="Card.TFrame")
        stats_frame.pack(fill="x")

        self.stat_labels = {}
        stat_keys = ["Nivel", "XP", "Vida", "Maná", "Fuerza", "Agilidad", "Inteligencia", "Puntos libres"]
        for sk in stat_keys:
            sf = ttk.Frame(stats_frame, style="Card.TFrame")
            sf.pack(fill="x", pady=2)
            lbl = ttk.Label(sf, text=sk + ":", font=(FONT_FAMILY, 9, "bold"), background=self.card_color, foreground=self.secondary_text)
            lbl.pack(side="left")
            val_lbl = ttk.Label(sf, text="", font=(FONT_FAMILY, 9), background=self.card_color)
            val_lbl.pack(side="right")
            self.stat_labels[sk] = val_lbl

        self.attr_buttons_frame = ttk.Frame(left_panel, style="Card.TFrame")
        self.attr_buttons_frame.pack(fill="x", pady=10)

        ttk.Label(self.attr_buttons_frame, text="Asignar Atributos:", font=(FONT_FAMILY, 9, "bold"), background=self.card_color).pack(anchor="w", pady=2)
        btn_f = ttk.Frame(self.attr_buttons_frame, style="Card.TFrame")
        btn_f.pack(fill="x")
        ttk.Button(btn_f, text="+ FZA", command=lambda: self.allocate_stat("str"), width=6).pack(side="left", padx=2, expand=True)
        ttk.Button(btn_f, text="+ AGI", command=lambda: self.allocate_stat("agi"), width=6).pack(side="left", padx=2, expand=True)
        ttk.Button(btn_f, text="+ INT", command=lambda: self.allocate_stat("int"), width=6).pack(side="left", padx=2, expand=True)

        ttk.Separator(left_panel, orient="horizontal").pack(fill="x", pady=10)

        res_title = ttk.Label(left_panel, text="RECURSOS DE LA PROVINCIA", font=(FONT_FAMILY, 10, "bold"), background=self.card_color, foreground=self.accent_color)
        res_title.pack(anchor="w", pady=5)

        resources_panel = ttk.Frame(left_panel, style="Card.TFrame")
        resources_panel.pack(fill="x")

        self.res_labels = {}
        for r_name in ["Oro", "Madera", "Piedra", "Comida", "Materiales"]:
            rf = ttk.Frame(resources_panel, style="Card.TFrame")
            rf.pack(fill="x", pady=1)
            ttk.Label(rf, text=r_name + ":", font=(FONT_FAMILY, 9), background=self.card_color).pack(side="left")
            val_lbl = ttk.Label(rf, text="0", font=(FONT_FAMILY, 9, "bold"), background=self.card_color, foreground=self.accent_color if r_name == "Oro" else self.text_color)
            val_lbl.pack(side="right")
            self.res_labels[r_name] = val_lbl

        ttk.Separator(left_panel, orient="horizontal").pack(fill="x", pady=10)
        self.day_lbl = ttk.Label(left_panel, text="Turno/Año: 1", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.success_color)
        self.day_lbl.pack(pady=5)

        end_turn_btn = ttk.Button(left_panel, text="AVANZAR DÍA", style="Gold.TButton", command=self.pass_turn, padding=[10, 10])
        end_turn_btn.pack(fill="x", pady=5)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        # Tab 1: Civilización
        self.tab_civilization = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_civilization, text="🏛️ CIVILIZACIÓN & REINO")
        self.setup_civilization_tab()

        # Tab 2: Exploración & Combate
        self.tab_adventure = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_adventure, text="⚔️ EXPLORAR & COMBATE")
        self.setup_adventure_tab()

        # Tab 3: Mercado & Inventario
        self.tab_market = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_market, text="💰 MERCADO & INVENTARIO")
        self.setup_market_tab()

        # Tab 4: Gremio & Profesiones
        self.tab_jobs = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_jobs, text="🛠️ PROFESIONES & GREMIO")
        self.setup_jobs_tab()

        self.setup_logs_panel()
        self.update_stats_display()

    def setup_logs_panel(self):
        log_frame = ttk.Frame(self.root, style="Card.TFrame", height=100)
        log_frame.pack(side="bottom", fill="x", padx=5, pady=5)
        log_frame.pack_propagate(False)

        ttk.Label(log_frame, text="Bitácora de Eventos de la Provincia:", font=(FONT_FAMILY, 9, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w", padx=10, pady=2)

        self.log_listbox = tk.Listbox(log_frame, bg=self.card_color, fg=self.secondary_text, font=(FONT_FAMILY, 9), relief="flat", highlightthickness=0)
        self.log_listbox.pack(fill="both", expand=True, padx=10, pady=2)
        self.update_logs()

    def update_logs(self):
        self.log_listbox.delete(0, tk.END)
        for log in reversed(self.engine.logs):
            self.log_listbox.insert(tk.END, log)

    def draw_lowpoly_avatar(self):
        self.avatar_canvas.delete("all")
        cls = self.engine.player.char_class if self.engine.player else "Guerrero"
        self.avatar_canvas.create_polygon(40, 10, 65, 30, 40, 70, 15, 30, fill="#fca5a5", outline="#f87171")
        self.avatar_canvas.create_polygon(40, 10, 40, 70, 15, 30, fill="#f87171")
        if cls == "Guerrero":
            self.avatar_canvas.create_polygon(40, 5, 55, 20, 25, 20, fill="#d97706", outline="#92400e")
            self.avatar_canvas.create_polygon(40, 5, 40, 20, 25, 20, fill="#92400e")
            self.avatar_canvas.create_polygon(25, 20, 10, 10, 20, 25, fill="#cbd5e1")
            self.avatar_canvas.create_polygon(55, 20, 70, 10, 60, 25, fill="#94a3b8")
        elif cls == "Mago":
            self.avatar_canvas.create_polygon(40, 2, 60, 25, 20, 25, fill="#1e3a8a", outline="#172554")
            self.avatar_canvas.create_polygon(40, 2, 40, 25, 20, 25, fill="#172554")
            self.avatar_canvas.create_polygon(40, 75, 55, 50, 25, 50, fill="#f1f5f9", outline="#e2e8f0")
        else:
            self.avatar_canvas.create_polygon(15, 30, 65, 30, 40, 50, fill="#18181b")
            self.avatar_canvas.create_rectangle(30, 35, 36, 38, fill="#fbbf24", outline="")
            self.avatar_canvas.create_rectangle(44, 35, 50, 38, fill="#fbbf24", outline="")

    def update_stats_display(self):
        p = self.engine.player
        if not p:
            return
        self.name_lbl.config(text=p.name)
        self.class_lbl.config(text=p.char_class)
        self.stat_labels["Nivel"].config(text=str(p.level))
        self.stat_labels["XP"].config(text=f"{p.xp}/{p.xp_to_next}")
        self.stat_labels["Vida"].config(text=f"{p.hp}/{p.max_hp}", foreground=self.danger_color if p.hp < p.max_hp*0.3 else self.text_color)
        self.stat_labels["Maná"].config(text=f"{p.mp}/{p.max_mp}", foreground=self.accent_color if p.mp < p.max_mp*0.3 else self.text_color)
        self.stat_labels["Fuerza"].config(text=str(p.strength))
        self.stat_labels["Agilidad"].config(text=str(p.agility))
        self.stat_labels["Inteligencia"].config(text=str(p.intelligence))
        self.stat_labels["Puntos libres"].config(text=str(p.stat_points), foreground=self.success_color if p.stat_points > 0 else self.secondary_text)
        self.res_labels["Oro"].config(text=str(p.gold))
        self.res_labels["Madera"].config(text=str(p.wood))
        self.res_labels["Piedra"].config(text=str(p.stone))
        self.res_labels["Comida"].config(text=str(p.food))
        self.res_labels["Materiales"].config(text=str(p.materials))
        self.day_lbl.config(text=f"Día/Año: {self.engine.turn}")

    def allocate_stat(self, stat):
        p = self.engine.player
        if p.stat_points <= 0:
            messagebox.showinfo("Sin Puntos", "No tienes puntos de atributo libres. Sube de nivel para conseguir más.")
            return
        p.stat_points -= 1
        if stat == "str":
            p.strength += 1
            p.max_hp += 5
            p.hp += 5
            self.engine.log("Aumentas Fuerza en +1 (HP Max +5)")
        elif stat == "agi":
            p.agility += 1
            self.engine.log("Aumentas Agilidad en +1")
        elif stat == "int":
            p.intelligence += 1
            p.max_mp += 3
            p.mp += 3
            self.engine.log("Aumentas Inteligencia en +1 (MP Max +3)")
        self.update_stats_display()
        self.update_logs()

    def pass_turn(self):
        p = self.engine.player
        if not p:
            return
        self.engine.turn += 1
        self.engine.log(f"--- Comienza el Día/Año {self.engine.turn} ---")
        hp_regen = int(p.max_hp * 0.1)
        mp_regen = int(p.max_mp * 0.1)
        p.hp = min(p.max_hp, p.hp + hp_regen)
        p.mp = min(p.max_mp, p.mp + mp_regen)
        houses = sum(1 for b in self.engine.buildings if b.type == "Casa")
        workshops = sum(1 for b in self.engine.buildings if b.type == "Taller")
        if houses > 0:
            p.gold += houses * 10
            self.engine.log(f"Tus Casas generaron +{houses * 10} de Oro pasivo.")
        if workshops > 0:
            p.materials += workshops * 2
            self.engine.log(f"Tus Talleres fabricaron +{workshops * 2} de Materiales avanzados.")
        for b in self.engine.buildings:
            if b.type == "Granja":
                b.ready_to_harvest = True
        for ani in self.engine.animals:
            ani.hunger = min(100, ani.hunger + 15)
            if ani.hunger > 80:
                ani.happiness = max(0, ani.happiness - 20)
                self.engine.log(f"¡Tu {ani.species} tiene mucha hambre!")
            else:
                ani.happiness = min(100, ani.happiness + 5)
                ani.growth = min(100, ani.growth + 20)
                if ani.growth >= 100:
                    ani.product_ready = True
        self.update_stats_display()
        self.update_logs()
        self.draw_civilization_map()
        self.refresh_animals_list()
        self.refresh_jobs_list()

    def setup_civilization_tab(self):
        top_bar = ttk.Frame(self.tab_civilization, padding=10)
        top_bar.pack(fill="x")

        ttk.Label(top_bar, text="🏛️ CIVILIZACIÓN & REINO", font=(FONT_FAMILY, 14, "bold"), foreground=self.accent_color).pack(side="left")

        self.build_status_lbl = ttk.Label(top_bar, text="Usa WASD/Flechas para moverte. Clic para seleccionar o construir.", font=(FONT_FAMILY, 9), foreground=self.secondary_text)
        self.build_status_lbl.pack(side="right")

        left_menu = ttk.Frame(self.tab_civilization, style="Card.TFrame", padding=10, width=240)
        left_menu.pack(side="left", fill="both", padx=5, pady=5)
        left_menu.pack_propagate(False)

        ttk.Label(left_menu, text="PLANOS DISPONIBLES", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w", pady=5)

        for b_name, costs in BUILDINGS_TYPES.items():
            frame = ttk.Frame(left_menu, style="Card.TFrame", padding=5)
            frame.pack(fill="x", pady=5)

            rb = tk.Radiobutton(frame, text=b_name, variable=self.blueprint_group, value=b_name,
                                font=(FONT_FAMILY, 10, "bold"), bg=self.card_color, fg=self.accent_color,
                                activebackground=self.card_color, activeforeground=self.text_color, selectcolor=self.bg_color,
                                command=self.on_blueprint_selected)
            rb.pack(anchor="w")

            cost_text = f"🌲{costs['wood']}  🪨{costs['stone']}  🪙{costs['gold']}"
            ttk.Label(frame, text=cost_text, font=(FONT_FAMILY, 8), foreground=self.gold_color, background=self.card_color).pack(anchor="w", padx=20)
            ttk.Label(frame, text=costs["desc"], font=(FONT_FAMILY, 8), foreground=self.secondary_text, wraplength=180, justify="left", background=self.card_color).pack(anchor="w", padx=20, pady=2)

        cancel_btn = ttk.Button(left_menu, text="Cancelar Plano", style="Danger.TButton", command=self.cancel_construction)
        cancel_btn.pack(fill="x", pady=10)

        ttk.Separator(left_menu, orient="horizontal").pack(fill="x", pady=5)
        ttk.Label(left_menu, text="CORRALES & ANIMALES", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w", pady=5)

        self.buy_animal_btn = ttk.Button(left_menu, text="Criar Animal", command=self.open_animal_breeder_dialog, state="disabled")
        self.buy_animal_btn.pack(fill="x", pady=5)

        self.map_frame = ttk.Frame(self.tab_civilization, padding=5)
        self.map_frame.pack(side="right", fill="both", expand=True)

        self.cols, self.rows = 6, 6
        self.cell_size = 75
        self.canvas_width = self.cols * self.cell_size
        self.canvas_height = self.rows * self.cell_size

        # Grid Canvas
        self.map_canvas = tk.Canvas(self.map_frame, width=self.canvas_width, height=self.canvas_height, bg="#2d2a26", highlightthickness=0)
        self.map_canvas.pack(expand=True)

        # Enable key focus on canvas clicks
        self.map_canvas.bind("<Button-1>", self.on_map_clicked)
        self.map_canvas.bind("<Key>", self.on_key_pressed)
        self.map_canvas.focus_set()

        self.draw_civilization_map()

    def on_blueprint_selected(self):
        bp = self.blueprint_group.get()
        if bp:
            self.build_status_lbl.config(text=f"Modo Construir: {bp}. Haz clic en el mapa.", foreground=self.accent_color)

    def cancel_construction(self):
        self.blueprint_group.set("")
        self.build_status_lbl.config(text="Usa WASD/Flechas para moverte. Clic para seleccionar o construir.", foreground=self.secondary_text)

    def draw_civilization_map(self):
        self.map_canvas.delete("all")

        # Draw realistic classical flagstone/grassy low-poly patches
        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = c * self.cell_size, r * self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size

                # Dynamic Roman floor pattern
                tile_color = "#383530" if (r + c) % 2 == 0 else "#2d2a26"
                self.map_canvas.create_rectangle(x1, y1, x2, y2, fill=tile_color, outline="#1f1d1a")

                # Roman paving stones
                self.map_canvas.create_polygon(x1+10, y1+15, x1+25, y1+10, x1+35, y1+25, x1+20, y1+35, fill="#4c4740", outline="")
                self.map_canvas.create_polygon(x1+45, y1+55, x1+65, y1+50, x1+55, y1+65, fill="#403c36", outline="")

        # Draw selection ring if something is selected
        if self.selected_object:
            # Active selected building ring
            if isinstance(self.selected_object, Building):
                x_sel = self.selected_object.c * self.cell_size
                y_sel = self.selected_object.r * self.cell_size
                self.map_canvas.create_oval(x_sel+5, y_sel+5, x_sel+70, y_sel+70, outline=self.accent_color, width=3)

        # Draw placed buildings
        for b in self.engine.buildings:
            self.draw_lowpoly_building(b)

        # Draw physical Character avatar
        if self.engine.player:
            self.draw_physical_character()

        # Update corral buttons
        corrals = sum(1 for b in self.engine.buildings if b.type == "Corral")
        if corrals > 0:
            self.buy_animal_btn.config(state="normal")
        else:
            self.buy_animal_btn.config(state="disabled")

    def draw_lowpoly_building(self, b):
        x_start = b.c * self.cell_size
        y_start = b.r * self.cell_size
        cs = self.cell_size
        cx, cy = x_start + cs/2, y_start + cs/2

        # Roman Architectural Details (0 A.D. Aesthetic)
        if b.type == "Casa":
            # Pillar foundation
            self.map_canvas.create_polygon(x_start+15, y_start+60, x_start+60, y_start+60, x_start+55, y_start+30, x_start+20, y_start+30, fill="#cbd5e1", outline="#94a3b8")
            # Wooden trim shadow
            self.map_canvas.create_polygon(x_start+15, y_start+30, x_start+38, y_start+30, x_start+38, y_start+60, x_start+15, y_start+60, fill="#94a3b8")
            # Hellenic style triangular clay roof (terracotta)
            self.map_canvas.create_polygon(x_start+10, y_start+30, cx, y_start+8, x_start+65, y_start+30, fill="#b45309", outline="#78350f")
            self.map_canvas.create_polygon(x_start+10, y_start+30, cx, y_start+8, cx, y_start+30, fill="#78350f")
            # Classical Roman Arched entrance
            self.map_canvas.create_oval(x_start+30, y_start+45, x_start+46, y_start+60, fill="#1c1917", outline="#78350f")
            self.map_canvas.create_rectangle(x_start+30, y_start+52, x_start+46, y_start+60, fill="#1c1917", outline="")

        elif b.type == "Granja":
            # Terracotta border garden plot
            self.map_canvas.create_polygon(x_start+8, y_start+52, x_start+38, y_start+18, x_start+68, y_start+38, x_start+38, y_start+68, fill="#78350f", outline="#451a03")
            # Golden wheat bundles (triangular vectors)
            self.map_canvas.create_polygon(x_start+20, y_start+40, x_start+25, y_start+22, x_start+28, y_start+40, fill="#fbbf24")
            self.map_canvas.create_polygon(x_start+35, y_start+48, x_start+40, y_start+30, x_start+43, y_start+48, fill="#d97706")
            self.map_canvas.create_polygon(x_start+48, y_start+42, x_start+52, y_start+25, x_start+56, y_start+42, fill="#fbbf24")
            # Classical Roman garden pillar
            self.map_canvas.create_rectangle(x_start+34, y_start+30, x_start+39, y_start+55, fill="#d1d5db", outline="#9ca3af")
            self.map_canvas.create_polygon(x_start+32, y_start+30, x_start+41, y_start+30, x_start+37, y_start+27, fill="#9ca3af")

        elif b.type == "Corral":
            # Ancient flagstone walls
            self.map_canvas.create_rectangle(x_start+12, y_start+12, x_start+63, y_start+63, fill="", outline="#78716c", width=3)
            # Pillars on corners
            self.map_canvas.create_rectangle(x_start+10, y_start+10, x_start+18, y_start+18, fill="#d6d3d1", outline="#a8a29e")
            self.map_canvas.create_rectangle(x_start+57, y_start+10, x_start+65, y_start+18, fill="#d6d3d1", outline="#a8a29e")
            self.map_canvas.create_rectangle(x_start+10, y_start+57, x_start+18, y_start+65, fill="#d6d3d1", outline="#a8a29e")
            self.map_canvas.create_rectangle(x_start+57, y_start+57, x_start+65, y_start+65, fill="#d6d3d1", outline="#a8a29e")

        elif b.type == "Taller":
            # Stone masonry workshop with black iron trim
            self.map_canvas.create_polygon(x_start+15, y_start+58, x_start+60, y_start+58, x_start+55, y_start+28, x_start+20, y_start+28, fill="#78716c", outline="#44403c")
            self.map_canvas.create_polygon(x_start+15, y_start+28, x_start+38, y_start+28, x_start+38, y_start+58, x_start+15, y_start+58, fill="#44403c")
            # Chimney with active low-poly smoke
            self.map_canvas.create_rectangle(x_start+44, y_start+12, x_start+52, y_start+28, fill="#292524", outline="#1c1917")
            self.map_canvas.create_polygon(x_start+40, y_start+8, x_start+45, y_start+2, x_start+50, y_start+8, fill="#a1a1aa", outline="")

        # Imperial Badge
        self.map_canvas.create_rectangle(x_start+48, y_start+46, x_start+72, y_start+66, fill="#7f1d1d", outline="#d97706")
        self.map_canvas.create_text(x_start+60, y_start+56, text=f"L.{b.level}", font=(FONT_FAMILY, 8, "bold"), fill="#f59e0b")

    def draw_physical_character(self):
        p = self.engine.player
        cx, cy = p.px, p.py

        # Selection ring for player
        self.map_canvas.create_oval(cx-18, cy-18, cx+18, cy+18, outline="#10b981", width=1, dash=(4, 2))

        if p.char_class == "Guerrero":
            # Hoplite Bronze Chestplate
            self.map_canvas.create_polygon(cx-10, cy+12, cx+10, cy+12, cx+6, cy-4, cx-6, cy-4, fill="#b45309", outline="#78350f")
            # Spartan / Hoplite Crimson Cape
            self.map_canvas.create_polygon(cx-10, cy+12, cx-15, cy+25, cx, cy+20, fill="#b91c1c")
            # Bronze Corinthian Helmet
            self.map_canvas.create_polygon(cx-6, cy-4, cx+6, cy-4, cx+4, cy-15, cx-4, cy-15, fill="#d97706", outline="#78350f")
            self.map_canvas.create_polygon(cx-1, cy-15, cx+1, cy-22, cx-4, cy-22, fill="#b91c1c") # Crest
            # Round Aspis Shield
            self.map_canvas.create_oval(cx-15, cy-2, cx-5, cy+8, fill="#d97706", outline="#92400e", width=2)
            # Bronze Spear
            self.map_canvas.create_line(cx+10, cy-15, cx+10, cy+20, fill="#78350f", width=2)
            self.map_canvas.create_polygon(cx+9, cy-15, cx+10, cy-21, cx+11, cy-15, fill="#cbd5e1")

        elif p.char_class == "Mago":
            # Long priestly ancient linen robes
            self.map_canvas.create_polygon(cx-8, cy+16, cx+8, cy+16, cx+4, cy-4, cx-4, cy-4, fill="#1e3a8a", outline="#1d4ed8")
            self.map_canvas.create_polygon(cx-4, cy-4, cx+4, cy-4, cx+3, cy-13, cx-3, cy-13, fill="#fca5a5") # Head
            # Toga sash
            self.map_canvas.create_line(cx-6, cy+10, cx+6, cy-4, fill="#fbbf24", width=3)
            # Ceremonial Golden Staff
            self.map_canvas.create_line(cx+10, cy-18, cx+10, cy+18, fill="#fbbf24", width=2)
            self.map_canvas.create_oval(cx+8, cy-22, cx+12, cy-18, fill="#f59e0b", outline="#eab308")

        else: # Ladrón
            # Agile Hostigador Leather Hood
            self.map_canvas.create_polygon(cx-7, cy+12, cx+7, cy+12, cx+4, cy-4, cx-4, cy-4, fill="#1c1917", outline="#44403c")
            self.map_canvas.create_polygon(cx-5, cy-4, cx+5, cy-4, cx, cy-16, fill="#292524", outline="#1c1917")
            # Glowing focus sash
            self.map_canvas.create_oval(cx-3, cy-10, cx+3, cy-5, fill="#a855f7", outline="")
            # Dual Bronze Gladii
            self.map_canvas.create_line(cx-11, cy+2, cx-15, cy-10, fill="#cbd5e1", width=2)
            self.map_canvas.create_line(cx+11, cy+2, cx+15, cy-10, fill="#cbd5e1", width=2)

    def on_key_pressed(self, event):
        p = self.engine.player
        if not p:
            return

        dx, dy = 0, 0
        step = 10

        key = event.keysym.lower()
        if key in ["w", "up"]:
            dy = -step
        elif key in ["s", "down"]:
            dy = step
        elif key in ["a", "left"]:
            dx = -step
        elif key in ["d", "right"]:
            dx = step

        new_px = p.px + dx
        new_py = p.py + dy

        # Boundary constraints
        if new_px < 15 or new_px > self.canvas_width - 15 or new_py < 15 or new_py > self.canvas_height - 15:
            return

        # Collision check with all placed buildings
        collision = False
        for b in self.engine.buildings:
            bx_min = b.c * self.cell_size
            by_min = b.r * self.cell_size
            bx_max = bx_min + self.cell_size
            by_max = by_min + self.cell_size

            # Box-collision with player radius padding
            if (new_px + 12 > bx_min and new_px - 12 < bx_max and
                new_py + 12 > by_min and new_py - 12 < by_max):
                collision = True
                break

        if not collision:
            p.px = new_px
            p.py = new_py
            self.draw_civilization_map()

    def on_map_clicked(self, event):
        self.map_canvas.focus_set() # Gain keyboard focus

        # Coordinate to grid cell
        c = event.x // self.cell_size
        r = event.y // self.cell_size

        # Check click matches a building
        clicked_b = next((b for b in self.engine.buildings if b.r == r and b.c == c), None)

        if clicked_b:
            self.selected_object = clicked_b
            self.blueprint_group.set("") # Reset build mode
            self.draw_civilization_map()
            self.open_building_options_dialog(clicked_b)
            return

        # Build structure
        bp = self.blueprint_group.get()
        if not bp:
            # Deselect current selected building if clicking empty space
            self.selected_object = None
            self.draw_civilization_map()
            return

        costs = BUILDINGS_TYPES[bp]
        p = self.engine.player

        if p.wood < costs["wood"] or p.stone < costs["stone"] or p.gold < costs["gold"]:
            messagebox.showerror("Recursos Insuficientes", "Tu civilización carece de materiales de construcción.")
            return

        p.wood -= costs["wood"]
        p.stone -= costs["stone"]
        p.gold -= costs["gold"]

        new_b = Building(bp, r, c)
        self.engine.buildings.append(new_b)
        self.engine.log(f"Has erigido un plano de {bp} en la zona ({r+1}, {c+1}).")

        self.blueprint_group.set("") # Reset build
        self.build_status_lbl.config(text="Usa WASD/Flechas para moverte. Clic para seleccionar o construir.", foreground=self.secondary_text)

        self.update_stats_display()
        self.draw_civilization_map()
        self.update_logs()

    def open_building_options_dialog(self, b):
        opt_window = tk.Toplevel(self.root)
        opt_window.title(f"Administrar {b.type}")
        opt_window.geometry("350x260")
        opt_window.configure(bg=self.bg_color)
        opt_window.resizable(False, False)
        opt_window.transient(self.root)
        opt_window.grab_set()

        p = self.engine.player
        up_costs = b.upgrade_costs()

        ttk.Label(opt_window, text=f"{b.type} (Nivel {b.level})", font=(FONT_FAMILY, 14, "bold"), foreground=self.accent_color).pack(pady=10)

        status_text = "Produciendo recursos para la civilización."
        if b.type == "Granja" and b.ready_to_harvest:
            status_text = "¡Campos de trigo maduros listos para la cosecha!"
        ttk.Label(opt_window, text=status_text, font=(FONT_FAMILY, 10, "italic"), foreground=self.success_color).pack(pady=5)

        btn_frame = ttk.Frame(opt_window)
        btn_frame.pack(pady=15, fill="x", padx=30)

        if b.type == "Granja" and b.ready_to_harvest:
            harvest_btn = ttk.Button(btn_frame, text="Cosechar Trigo", style="Success.TButton",
                                     command=lambda: self.harvest_farm(b, opt_window))
            harvest_btn.pack(fill="x", pady=5)

        upgrade_btn = ttk.Button(btn_frame, text=f"Mejorar (🌲{up_costs['wood']} 🪨{up_costs['stone']} 🪙{up_costs['gold']})",
                                 command=lambda: self.upgrade_building(b, up_costs, opt_window))
        upgrade_btn.pack(fill="x", pady=5)

        sell_val = int(BUILDINGS_TYPES[b.type]["gold"] * 0.5)
        sell_btn = ttk.Button(btn_frame, text=f"Demoler & Reclamar (+{sell_val} Oro)", style="Danger.TButton",
                              command=lambda: self.sell_building(b, sell_val, opt_window))
        sell_btn.pack(fill="x", pady=5)

    def harvest_farm(self, b, window):
        p = self.engine.player
        b.ready_to_harvest = False
        trigo_yield = 2 + (b.level * 2)
        p.inventory["Trigo"] = p.inventory.get("Trigo", 0) + trigo_yield
        leveled_up = p.gain_job_xp("Granjero", 25)
        self.engine.log(f"Cosechaste {trigo_yield} de Trigo en los campos imperiales. Granjero obtiene +25 XP.")
        if leveled_up:
            self.engine.log("¡Tu nivel de Granjero ha aumentado!")
        self.update_stats_display()
        self.draw_civilization_map()
        self.update_logs()
        window.destroy()

    def upgrade_building(self, b, costs, window):
        p = self.engine.player
        if p.wood < costs["wood"] or p.stone < costs["stone"] or p.gold < costs["gold"]:
            messagebox.showerror("Recursos Insuficientes", "Faltan recursos para la expansión arquitectónica.")
            return
        p.wood -= costs["wood"]
        p.stone -= costs["stone"]
        p.gold -= costs["gold"]
        b.level += 1
        self.engine.log(f"¡Has expandido tu {b.type} al nivel {b.level}!")
        self.update_stats_display()
        self.draw_civilization_map()
        self.update_logs()
        window.destroy()

    def sell_building(self, b, value, window):
        p = self.engine.player
        p.gold += value
        self.engine.buildings.remove(b)
        self.engine.log(f"Demoliste {b.type} y recuperaste +{value} Oro.")
        self.selected_object = None
        self.update_stats_display()
        self.draw_civilization_map()
        self.update_logs()
        window.destroy()

    def setup_adventure_tab(self):
        self.left_adv_frame = ttk.Frame(self.tab_adventure, padding=10, style="Card.TFrame", width=340)
        self.left_adv_frame.pack(side="left", fill="both", padx=5, pady=5)
        self.left_adv_frame.pack_propagate(False)

        ttk.Label(self.left_adv_frame, text="REINOS DE EXPLORACIÓN", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w", pady=5)

        self.realm_selector = tk.StringVar(value="Bosque de los Susurros")

        for r_name, r_info in REALMS_INFO.items():
            rf = ttk.Frame(self.left_adv_frame, style="Card.TFrame", padding=5)
            rf.pack(fill="x", pady=4)

            rb = tk.Radiobutton(rf, text=f"{r_name} (Nivel {r_info['level']}+)", variable=self.realm_selector, value=r_name,
                                font=(FONT_FAMILY, 10, "bold"), bg=self.card_color, fg=r_info["color"],
                                activebackground=self.card_color, activeforeground=self.text_color, selectcolor=self.bg_color)
            rb.pack(anchor="w")

            monsters_list = "Monstruos: " + ", ".join(r_info["monsters"])
            ttk.Label(rf, text=monsters_list, font=(FONT_FAMILY, 8), foreground=self.secondary_text, wraplength=280, justify="left", background=self.card_color).pack(anchor="w", padx=20)

        ttk.Separator(self.left_adv_frame, orient="horizontal").pack(fill="x", pady=10)

        ttk.Label(self.left_adv_frame, text="CAZAR EN EL BOSQUE", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w", pady=5)
        ttk.Label(self.left_adv_frame, text="Caza animales salvajes para conseguir Comida y pieles.", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color).pack(anchor="w", pady=2)

        hunt_btn = ttk.Button(self.left_adv_frame, text="Ir de Caza (-15 Maná)", style="Accent.TButton", command=self.hunt_animals)
        hunt_btn.pack(fill="x", pady=5)

        ttk.Separator(self.left_adv_frame, orient="horizontal").pack(fill="x", pady=10)
        self.explore_btn = ttk.Button(self.left_adv_frame, text="EXPLORAR REINO", style="Success.TButton", command=self.explore_realm)
        self.explore_btn.pack(fill="x", pady=10, ipady=5)

        self.right_adv_frame = ttk.Frame(self.tab_adventure, padding=10)
        self.right_adv_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        self.arena_title = ttk.Label(self.right_adv_frame, text="ARENA DE COMBATE", font=(FONT_FAMILY, 14, "bold"), foreground=self.danger_color)
        self.arena_title.pack(anchor="w", pady=5)

        self.battle_arena = ttk.Frame(self.right_adv_frame, style="Card.TFrame", padding=15)
        self.battle_arena.pack(fill="both", expand=True)

        self.init_empty_arena()

    def init_empty_arena(self):
        for widget in self.battle_arena.winfo_children():
            widget.destroy()

        banner_canvas = tk.Canvas(self.battle_arena, width=200, height=180, bg=self.card_color, highlightthickness=0)
        banner_canvas.pack(pady=20)

        # Beautiful lowpoly shield
        banner_canvas.create_polygon(100, 20, 150, 40, 140, 120, 100, 160, 60, 120, 50, 40, fill="#7f1d1d", outline="#d97706", width=3)
        banner_canvas.create_polygon(100, 30, 140, 46, 132, 112, 100, 146, 68, 112, 60, 46, fill="#991b1b")
        banner_canvas.create_line(40, 150, 160, 30, fill="#cbd5e1", width=6)
        banner_canvas.create_rectangle(50, 140, 65, 145, fill="#d97706")
        banner_canvas.create_line(160, 150, 40, 30, fill="#cbd5e1", width=6)
        banner_canvas.create_rectangle(135, 140, 150, 145, fill="#d97706")

        ttk.Label(self.battle_arena, text="Explora las provincias bárbaras en busca de gloria, oro y tesoros antiguos.",
                  font=(FONT_FAMILY, 10, "italic"), foreground=self.secondary_text, background=self.card_color, justify="center", wraplength=400).pack(pady=10)

    def hunt_animals(self):
        p = self.engine.player
        if p.mp < 15:
            messagebox.showwarning("Sin Maná", "No tienes suficiente Maná para ir a cazar.")
            return
        p.mp -= 15
        success_chance = 0.5 + (p.agility * 0.02)
        if random.random() < success_chance:
            food_gained = random.randint(15, 30)
            p.food += food_gained
            p.inventory["Hierbas"] = p.inventory.get("Hierbas", 0) + 2
            leveled_up = p.gain_job_xp("Cazador", 35)
            self.engine.log(f"Caza exitosa! Reclamas +{food_gained} de Comida. Cazador +35 XP.")
            if leveled_up:
                self.engine.log("¡Tu nivel de Cazador ha aumentado!")
        else:
            self.engine.log("La presa escapó... Pero obtienes +10 XP de Cazador.")
            p.gain_job_xp("Cazador", 10)
        self.update_stats_display()
        self.update_logs()
        self.refresh_jobs_list()

    def explore_realm(self):
        p = self.engine.player
        realm_name = self.realm_selector.get()
        realm = REALMS_INFO[realm_name]
        if p.hp <= p.max_hp * 0.15:
            messagebox.showwarning("Poca Vida", "Estás demasiado débil para explorar. ¡Cúrate primero!")
            return
        self.engine.log(f"Explorando {realm_name}...")
        if random.random() < 0.3:
            found_wood = random.randint(10, 25) * realm["level"]
            found_stone = random.randint(5, 15) * realm["level"]
            p.wood += found_wood
            p.stone += found_stone
            self.engine.log(f"¡Encontraste recursos antiguos! Obtienes +{found_wood} Madera y +{found_stone} Piedra.")
            self.update_stats_display()
            self.update_logs()
        else:
            m_name = random.choice(realm["monsters"])
            m_lvl = random.randint(realm["level"], realm["level"] + 2)
            monster = Monster(m_name, m_lvl)
            self.engine.log(f"¡Un peligroso {m_name} (Nivel {m_lvl}) ataca tu legión!")
            self.update_logs()
            self.start_combat_interface(monster)

    def start_combat_interface(self, monster):
        for widget in self.battle_arena.winfo_children():
            widget.destroy()
        ttk.Label(self.battle_arena, text=f"Combate: {monster.name}", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.danger_color).pack(pady=5)
        self.monster_hp_lbl = ttk.Label(self.battle_arena, text=f"HP: {monster.hp}/{monster.max_hp}", font=(FONT_FAMILY, 10, "bold"), background=self.card_color)
        self.monster_hp_lbl.pack()
        self.monster_hp_bar = ttk.Progressbar(self.battle_arena, length=300, mode="determinate")
        self.monster_hp_bar.pack(pady=5)
        self.update_monster_hp_bar(monster)
        self.combat_text = tk.Text(self.battle_arena, height=6, bg=self.bg_color, fg=self.text_color, font=(FONT_FAMILY, 9), relief="flat")
        self.combat_text.pack(fill="x", pady=10, padx=10)
        self.combat_text.insert(tk.END, f"¡Comienza el combate con {monster.name}!\n")
        self.combat_text.config(state="disabled")

        act_frame = ttk.Frame(self.battle_arena, style="Card.TFrame")
        act_frame.pack(fill="x", pady=10)
        att_btn = ttk.Button(act_frame, text="⚔️ Gladius", command=lambda: self.combat_action("attack", monster))
        att_btn.pack(side="left", padx=5, expand=True, fill="x")
        skill_name = CLASSES_INFO[self.engine.player.char_class]["skills"][0]
        skill_btn = ttk.Button(act_frame, text=f"✨ {skill_name}", command=lambda: self.combat_action("skill", monster))
        skill_btn.pack(side="left", padx=5, expand=True, fill="x")
        heal_btn = ttk.Button(act_frame, text="🧪 Poción", command=lambda: self.combat_action("potion", monster))
        heal_btn.pack(side="left", padx=5, expand=True, fill="x")
        esc_btn = ttk.Button(act_frame, text="🏃 Retirada", style="Danger.TButton", command=lambda: self.combat_action("escape", monster))
        esc_btn.pack(side="left", padx=5, expand=True, fill="x")

    def update_monster_hp_bar(self, monster):
        pct = (monster.hp / monster.max_hp) * 100
        self.monster_hp_bar["value"] = pct
        self.monster_hp_lbl.config(text=f"HP del Monstruo: {monster.hp}/{monster.max_hp}")

    def combat_log(self, text):
        self.combat_text.config(state="normal")
        self.combat_text.insert(tk.END, text + "\n")
        self.combat_text.see(tk.END)
        self.combat_text.config(state="disabled")

    def combat_action(self, action, monster):
        p = self.engine.player
        if action == "attack":
            dmg = random.randint(p.strength - 2, p.strength + 3)
            if p.char_class == "Ladrón" and random.random() < 0.25:
                dmg = int(dmg * 1.5)
                self.combat_log("¡GOLPE CRÍTICO!")
            monster.hp = max(0, monster.hp - dmg)
            self.combat_log(f"Atacas a {monster.name} infligiendo {dmg} de daño.")
        elif action == "skill":
            skill_name = CLASSES_INFO[p.char_class]["skills"][0]
            mp_cost = 15
            if p.mp < mp_cost:
                messagebox.showwarning("Sin Maná", "No tienes suficiente maná para usar esta habilidad.")
                return
            p.mp -= mp_cost
            if p.char_class == "Mago":
                dmg = random.randint(p.intelligence * 2, p.intelligence * 3)
                self.combat_log(f"Lanzas Bola de Fuego infligiendo {dmg} de daño elemental.")
            elif p.char_class == "Guerrero":
                dmg = random.randint(p.strength + 5, p.strength + 10)
                self.combat_log(f"Usas Golpe de Escudo infligiendo {dmg} de daño de aplastamiento.")
            else:
                dmg = random.randint(p.agility + 6, p.agility + 12)
                self.combat_log(f"Realizas una Puñalada Rápida causando {dmg} de daño.")
            monster.hp = max(0, monster.hp - dmg)
        elif action == "potion":
            if p.inventory.get("Poción de Vida", 0) <= 0:
                messagebox.showwarning("Sin Pociones", "No tienes Pociones de Vida.")
                return
            p.inventory["Poción de Vida"] -= 1
            heal = int(p.max_hp * 0.5)
            p.hp = min(p.max_hp, p.hp + heal)
            self.combat_log(f"Bebes una Poción de Vida. Recuperas {heal} HP.")
        elif action == "escape":
            escape_chance = 0.4 + (p.agility * 0.02)
            if random.random() < escape_chance:
                self.engine.log("Efectuaste una retirada táctica.")
                self.init_empty_arena()
                self.update_stats_display()
                self.update_logs()
                return
            else:
                self.combat_log("¡La retirada falló!")
        self.update_monster_hp_bar(monster)
        if monster.hp <= 0:
            self.on_combat_victory(monster)
            return
        monster_dmg = max(1, random.randint(monster.attack - 3, monster.attack + 2) - int(p.strength * 0.15))
        p.hp = max(0, p.hp - monster_dmg)
        self.combat_log(f"¡{monster.name} te ataca infligiendo {monster_dmg} de daño!")
        if p.hp <= 0:
            self.on_combat_defeat()
            return
        self.update_stats_display()

    def on_combat_victory(self, monster):
        p = self.engine.player
        gold_gained = monster.gold_reward
        if p.char_class == "Ladrón":
            gold_gained = int(gold_gained * 1.3)
        xp_gained = monster.xp_reward
        p.gold += gold_gained
        msgs = p.add_xp(xp_gained)
        if random.random() < 0.4:
            p.inventory["Poción de Vida"] = p.inventory.get("Poción de Vida", 0) + 1
            self.engine.log("El monstruo soltó una Poción de Vida.")
        self.engine.log(f"¡Victoria! Derrotaste a {monster.name}. Ganas +{gold_gained} de Oro y +{xp_gained} XP.")
        for msg in msgs:
            self.engine.log(msg)
        self.update_stats_display()
        self.init_empty_arena()
        self.update_logs()

    def on_combat_defeat(self):
        p = self.engine.player
        loss = int(p.gold * 0.25)
        p.gold = max(0, p.gold - loss)
        p.hp = int(p.max_hp * 0.3)
        self.engine.log(f"Fuiste derrotado... Te rescatan mercaderes, pero pierdes -{loss} de oro como pago.")
        self.update_stats_display()
        self.init_empty_arena()
        self.update_logs()

    def open_animal_breeder_dialog(self):
        breed_window = tk.Toplevel(self.root)
        breed_window.title("Comprar / Criar Animal")
        breed_window.geometry("380x350")
        breed_window.configure(bg=self.bg_color)
        breed_window.resizable(False, False)
        breed_window.transient(self.root)
        breed_window.grab_set()
        ttk.Label(breed_window, text="CRIADERO DE ANIMALES", font=(FONT_FAMILY, 14, "bold"), foreground=self.accent_color).pack(pady=10)
        p = self.engine.player
        for name, info in ANIMAL_TYPES.items():
            frame = ttk.Frame(breed_window, style="Card.TFrame", padding=5)
            frame.pack(fill="x", pady=4, padx=20)
            lbl = ttk.Label(frame, text=f"{name} - 🪙{info['cost']} Oro", font=(FONT_FAMILY, 10, "bold"), background=self.card_color)
            lbl.pack(side="left")
            btn = ttk.Button(frame, text="Comprar", style="Success.TButton",
                             command=lambda n=name, i=info: self.buy_animal(n, i, breed_window))
            btn.pack(side="right")
            desc_lbl = ttk.Label(frame, text=f"Produce: {info['product']} | Alimento: {info['feed_cost']} Trigo", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color)
            desc_lbl.pack(anchor="w", side="bottom", padx=5)

    def buy_animal(self, name, info, window):
        p = self.engine.player
        if p.gold < info["cost"]:
            messagebox.showerror("Sin Oro", "Faltan fondos imperiales para adquirir este animal.")
            return
        p.gold -= info["cost"]
        new_animal = Animal(name, info["color"], info["feed_cost"], info["product"], info["gain"])
        self.engine.animals.append(new_animal)
        self.engine.log(f"Compraste un {name} para tu Corral.")
        self.update_stats_display()
        self.refresh_animals_list()
        self.update_logs()
        window.destroy()

    def setup_market_tab(self):
        buy_frame = ttk.Frame(self.tab_market, padding=10, style="Card.TFrame")
        buy_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        ttk.Label(buy_frame, text="COMPRAR SUMINISTROS", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.success_color).pack(anchor="w", pady=5)

        for item, prices in ITEMS_PRICE.items():
            if item in ["Lana", "Huevo", "Leche", "Trufa"]:
                continue

            f = ttk.Frame(buy_frame, style="Card.TFrame", padding=5)
            f.pack(fill="x", pady=3)

            ttk.Label(f, text=f"{item} (🪙{prices['buy']} Oro)", font=(FONT_FAMILY, 10), background=self.card_color).pack(side="left")

            btn = ttk.Button(f, text="Comprar 1", style="Success.TButton", command=lambda n=item, p=prices["buy"]: self.buy_item(n, p))
            btn.pack(side="right")

        sell_frame = ttk.Frame(self.tab_market, padding=10, style="Card.TFrame")
        sell_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        ttk.Label(sell_frame, text="TU ALMACÉN / INVENTARIO", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w", pady=5)

        self.inventory_list_frame = ttk.Frame(sell_frame, style="Card.TFrame")
        self.inventory_list_frame.pack(fill="both", expand=True, pady=5)

        self.refresh_inventory_display()

    def buy_item(self, item_name, price):
        p = self.engine.player
        if p.gold < price:
            messagebox.showerror("Sin Oro", f"No tienes suficiente Oro para comprar {item_name}.")
            return

        p.gold -= price
        p.inventory[item_name] = p.inventory.get(item_name, 0) + 1
        self.engine.log(f"Compraste 1x {item_name} por {price} Oro.")

        self.update_stats_display()
        self.refresh_inventory_display()
        self.update_logs()

    def sell_item(self, item_name, price):
        p = self.engine.player
        if p.inventory.get(item_name, 0) <= 0:
            return

        p.inventory[item_name] -= 1
        p.gold += price
        self.engine.log(f"Vendiste 1x {item_name} por {price} Oro.")

        self.update_stats_display()
        self.refresh_inventory_display()
        self.update_logs()

    def refresh_inventory_display(self):
        for widget in self.inventory_list_frame.winfo_children():
            widget.destroy()

        p = self.engine.player
        if not p:
            return

        for item, count in p.inventory.items():
            if count <= 0:
                continue

            f = ttk.Frame(self.inventory_list_frame, style="Card.TFrame", padding=3)
            f.pack(fill="x", pady=2)

            ttk.Label(f, text=f"{item} x{count}", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(side="left")

            prices = ITEMS_PRICE.get(item)
            if prices:
                sell_btn = ttk.Button(f, text=f"Vender (🪙{prices['sell']})", style="Danger.TButton",
                                      command=lambda n=item, pr=prices["sell"]: self.sell_item(n, pr))
                sell_btn.pack(side="right")

    def setup_jobs_tab(self):
        left_jobs = ttk.Frame(self.tab_jobs, padding=10, style="Card.TFrame", width=340)
        left_jobs.pack(side="left", fill="both", padx=5, pady=5)
        left_jobs.pack_propagate(False)

        ttk.Label(left_jobs, text="NIVEL DE PROFESIONES", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w", pady=5)

        self.jobs_list_frame = ttk.Frame(left_jobs, style="Card.TFrame")
        self.jobs_list_frame.pack(fill="both", expand=True, pady=10)

        self.right_jobs = ttk.Frame(self.tab_jobs, padding=10, style="Card.TFrame")
        self.right_jobs.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        ttk.Label(self.right_jobs, text="GREMIO DE TRABAJO", font=(FONT_FAMILY, 12, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w", pady=5)

        ttk.Label(self.right_jobs, text="¡Realiza tareas del gremio para recolectar recursos y subir de nivel!", font=(FONT_FAMILY, 9, "italic"), background=self.card_color, foreground=self.secondary_text).pack(anchor="w", pady=5)

        mine_frame = ttk.Frame(self.right_jobs, style="Card.TFrame", padding=8, relief="solid", borderwidth=1)
        mine_frame.pack(fill="x", pady=5)
        ttk.Label(mine_frame, text="Picar en la Cantera de Piedra", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w")
        ttk.Label(mine_frame, text="Consume 10 Maná. Obtienes Piedra y XP de Minero.", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color).pack(anchor="w")
        ttk.Button(mine_frame, text="Trabajar como Minero", command=self.work_miner).pack(anchor="e", pady=2)

        alch_frame = ttk.Frame(self.right_jobs, style="Card.TFrame", padding=8, relief="solid", borderwidth=1)
        alch_frame.pack(fill="x", pady=5)
        ttk.Label(alch_frame, text="Destilar Hierbas en el Caldero", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w")
        ttk.Label(alch_frame, text="Consume 3 Hierbas. Fabrica Poción de Vida/Maná y XP de Alquimista.", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color).pack(anchor="w")
        ttk.Button(alch_frame, text="Destilar Alquimia", command=self.work_alchemist).pack(anchor="e", pady=2)

        self.refresh_jobs_list()

    def work_miner(self):
        p = self.engine.player
        if p.mp < 10:
            messagebox.showwarning("Sin Maná", "No tienes suficiente Maná para picar piedra.")
            return

        p.mp -= 10
        stone_gained = random.randint(3, 8) + p.jobs["Minero"]["level"]
        p.stone += stone_gained

        leveled_up = p.gain_job_xp("Minero", 25)
        self.engine.log(f"Picando piedra: Ganas +{stone_gained} Piedra. Minero +25 XP.")
        if leveled_up:
            self.engine.log("¡Tu nivel de Minero ha aumentado!")

        self.update_stats_display()
        self.refresh_jobs_list()
        self.update_logs()

    def work_alchemist(self):
        p = self.engine.player
        if p.inventory.get("Hierbas", 0) < 3:
            messagebox.showwarning("Faltan Hierbas", "Necesitas al menos 3 Hierbas para destilar pociones.")
            return

        p.inventory["Hierbas"] -= 3
        potion_type = random.choice(["Poción de Vida", "Poción de Maná"])
        p.inventory[potion_type] = p.inventory.get(potion_type, 0) + 1

        leveled_up = p.gain_job_xp("Alquimista", 30)
        self.engine.log(f"Alquimia destilada: Has creado 1x {potion_type}. Alquimista +30 XP.")
        if leveled_up:
            self.engine.log("¡Tu nivel de Alquimista ha aumentado!")

        self.update_stats_display()
        self.refresh_jobs_list()
        self.refresh_inventory_display()
        self.update_logs()

    def refresh_jobs_list(self):
        for widget in self.jobs_list_frame.winfo_children():
            widget.destroy()

        p = self.engine.player
        if not p:
            return

        for job_name, info in p.jobs.items():
            f = ttk.Frame(self.jobs_list_frame, style="Card.TFrame", padding=5, relief="flat")
            f.pack(fill="x", pady=4)

            ttk.Label(f, text=f"{job_name} (Nivel {info['level']})", font=(FONT_FAMILY, 10, "bold"), background=self.card_color).pack(anchor="w")

            pct = (info["xp"] / info["xp_needed"]) * 100
            pb = ttk.Progressbar(f, length=200, value=pct, mode="determinate")
            pb.pack(anchor="w", pady=2)

            ttk.Label(f, text=f"XP: {info['xp']}/{info['xp_needed']}", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color).pack(anchor="w")

    def refresh_animals_list(self):
        if not hasattr(self, "animals_section"):
            self.animals_section = ttk.Frame(self.tab_civilization, padding=10, style="Card.TFrame", height=200, width=240)
            self.animals_section.pack(side="left", fill="both", padx=5, pady=5)
            self.animals_section.pack_propagate(False)

            ttk.Label(self.animals_section, text="NUESTROS ANIMALES", font=(FONT_FAMILY, 10, "bold"), background=self.card_color, foreground=self.accent_color).pack(anchor="w")

            self.animals_list_canvas = tk.Canvas(self.animals_section, bg=self.card_color, highlightthickness=0)
            self.animals_list_canvas.pack(fill="both", expand=True)

            self.animals_scroll_frame = ttk.Frame(self.animals_list_canvas, style="Card.TFrame")
            self.animals_list_canvas.create_window((0, 0), window=self.animals_scroll_frame, anchor="nw")

        for widget in self.animals_scroll_frame.winfo_children():
            widget.destroy()

        for i, ani in enumerate(self.engine.animals):
            f = ttk.Frame(self.animals_scroll_frame, style="Card.TFrame", padding=3, relief="solid", borderwidth=1)
            f.pack(fill="x", pady=2, width=210)

            hunger_status = "Hambre" if ani.hunger > 60 else "Saciado"
            lbl = ttk.Label(f, text=f"{ani.species} ({hunger_status})", font=(FONT_FAMILY, 9, "bold"), background=self.card_color)
            lbl.pack(anchor="w")

            growth_lbl = ttk.Label(f, text=f"Crecimiento: {ani.growth}%", font=(FONT_FAMILY, 8), foreground=self.secondary_text, background=self.card_color)
            growth_lbl.pack(anchor="w")

            btn_f = ttk.Frame(f, style="Card.TFrame")
            btn_f.pack(fill="x", pady=2)

            feed_btn = ttk.Button(btn_f, text="Alimentar 🌾", width=10,
                                  command=lambda a=ani: self.feed_animal(a))
            feed_btn.pack(side="left", padx=2)

            collect_btn = ttk.Button(btn_f, text="Recolectar", width=10, style="Success.TButton",
                                     command=lambda a=ani: self.collect_animal_product(a))
            collect_btn.pack(side="right", padx=2)

            if not ani.product_ready:
                collect_btn.config(state="disabled")

    def feed_animal(self, ani):
        p = self.engine.player
        if p.inventory.get("Trigo", 0) < ani.feed_cost:
            messagebox.showwarning("Sin Trigo", f"Necesitas {ani.feed_cost}x Trigo para alimentar a esta {ani.species}.")
            return

        p.inventory["Trigo"] -= ani.feed_cost
        ani.hunger = max(0, ani.hunger - 40)
        ani.growth = min(100, ani.growth + 15)
        if ani.growth >= 100:
            ani.product_ready = True

        self.engine.log(f"Alimentaste a la {ani.species}. Hambre disminuida, Crecimiento +15%.")

        self.update_stats_display()
        self.refresh_animals_list()
        self.refresh_inventory_display()
        self.update_logs()

    def collect_animal_product(self, ani):
        p = self.engine.player
        ani.product_ready = False
        ani.growth = 0

        p.inventory[ani.product] = p.inventory.get(ani.product, 0) + 1

        leveled_up = p.gain_job_xp("Granjero", 20)
        self.engine.log(f"Recolectaste 1x {ani.product} de la {ani.species}. Granjero +20 XP.")
        if leveled_up:
            self.engine.log("¡Tu nivel de Granjero ha aumentado!")

        self.update_stats_display()
        self.refresh_animals_list()
        self.refresh_inventory_display()
        self.refresh_jobs_list()
        self.update_logs()


if __name__ == "__main__":
    root = tk.Tk()
    app = GameGUI(root)
    root.mainloop()
