import pygame
import pygame_gui
import random
import json
import os

pygame.init()

info = pygame.display.Info()
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h - 70

PANEL_WIDTH = 400
SIM_WIDTH = SCREEN_WIDTH - PANEL_WIDTH
HEIGHT = SCREEN_HEIGHT

window = pygame.display.set_mode((SCREEN_WIDTH, HEIGHT))
pygame.display.set_caption("Particle Life")

manager = pygame_gui.UIManager((SCREEN_WIDTH, HEIGHT))

atoms = []

params = {
    # red
    "red_red": 0.0, 
    "red_yellow": 0.0, 
    "red_green": 0.0, 
    "red_blue": 0.0,
    # yelow
    "yellow_red": 0.0, 
    "yellow_yellow": 0.0, 
    "yellow_green": 0.0, 
    "yellow_blue": 0.0,
    # green
    "green_red": 0.0, 
    "green_yellow": 0.0, 
    "green_green": 0.0, 
    "green_blue": 0.0,
    # blue
    "blue_red": 0.0, 
    "blue_yellow": 0.0, 
    "blue_green": 0.0, 
    "blue_blue": 0.0,
}

physics = {
    # red
    "red_range": 100, "red_damping": 0.5, "red_force": 1.0, "red_count": 75,
    "red_repel_range": 20, "red_repel_force": 0.0, "red_wall_range": 50, "red_wall_force": 0.5,
    # yellow
    "yellow_range": 100, "yellow_damping": 0.5, "yellow_force": 1.0, "yellow_count": 75,
    "yellow_repel_range": 20, "yellow_repel_force": 0.0, "yellow_wall_range": 50, "yellow_wall_force": 0.5,
    # green
    "green_range": 100, "green_damping": 0.5, "green_force": 1.0, "green_count": 75,
    "green_repel_range": 20, "green_repel_force": 0.0, "green_wall_range": 50, "green_wall_force": 0.5,
    # blue
    "blue_range": 100, "blue_damping": 0.5, "blue_force": 1.0, "blue_count": 75,
    "blue_repel_range": 20, "blue_repel_force": 0.0, "blue_wall_range": 50, "blue_wall_force": 0.5,
}

physics_defaults = {
    "range": 0, "damping": 0.5, "force": 0, "count": 100,
    "repel_range": 0, "repel_force": 0, "wall_range": 0, "wall_force": 0,
}

def draw(surface, x, y, color, size):
    pygame.draw.circle(surface, color, (int(x), int(y)), size)

def atom(x, y, c):
    return {"x": x, "y": y, "vx": 0, "vy": 0, "color": c}

def randomx():
    return random.randint(50, SIM_WIDTH - 50)

def randomy():
    return random.randint(50, HEIGHT - 50)

def create(number, color):
    group = []
    for i in range(number):
        group.append(atom(randomx(), randomy(), color))
        atoms.append(group[i])
    return group

# physics
def rule(atoms1, atoms2, g, color_name):
    interaction_range = physics[f"{color_name}_range"]
    damping = physics[f"{color_name}_damping"]
    force_mult = physics[f"{color_name}_force"]
    repel_range = physics[f"{color_name}_repel_range"]
    repel_force = physics[f"{color_name}_repel_force"]
    wall_range = physics[f"{color_name}_wall_range"]
    wall_force = physics[f"{color_name}_wall_force"]
    
    # Attraction forces
    for i in range(len(atoms1)):
        fx = 0
        fy = 0
        for j in range(len(atoms2)):
            a = atoms1[i]
            b = atoms2[j]
            dx = a["x"] - b["x"] #dx and dy are the direction
            dy = a["y"] - b["y"]
            d = (dx * dx + dy * dy) ** 0.5
            if 0 < d < repel_range:
                F = -repel_force / d # divided by d closer particles repel harder
                fx += F * dx
                fy += F * dy
            elif 0 < d < interaction_range:
                F = (g * force_mult) / d
                fx += F * dx
                fy += F * dy
        
        # Wall repulsion
        a = atoms1[i]
        if wall_force > 0:
            if a["x"] < wall_range: # left
                fx += wall_force * (wall_range - a["x"]) / wall_range
            if a["x"] > SIM_WIDTH - wall_range: # right
                fx -= wall_force * (a["x"] - (SIM_WIDTH - wall_range)) / wall_range
            if a["y"] < wall_range: # top
                fy += wall_force * (wall_range - a["y"]) / wall_range
            if a["y"] > HEIGHT - wall_range: # bottom
                fy -= wall_force * (a["y"] - (HEIGHT - wall_range)) / wall_range
        # Velocity updates
        a["vx"] = (a["vx"] + fx) * damping # updates velocity for the particle
        a["vy"] = (a["vy"] + fy) * damping
        a["x"] += a["vx"] # adds it to the position
        a["y"] += a["vy"]
        
        # Hard wall bounce, in case any escape the repulsion
        if a["x"] <= 0 or a["x"] >= SIM_WIDTH: #right and left sides of the walls
            a["vx"] *= -1
            a["x"] = max(1, min(a["x"], SIM_WIDTH - 1)) # Teleports back if they go too far
        if a["y"] <= 0 or a["y"] >= HEIGHT: # top and bottom
            a["vy"] *= -1
            a["y"] = max(1, min(a["y"], HEIGHT - 1))

def reset_particles():
    global atoms, red, yellow, green, blue
    atoms = []
    red = create(int(physics["red_count"]), "red")
    yellow = create(int(physics["yellow_count"]), "yellow")
    green = create(int(physics["green_count"]), "green")
    blue = create(int(physics["blue_count"]), "blue")

panel_rect = pygame.Rect(SIM_WIDTH, 0, PANEL_WIDTH, HEIGHT)

col1_x = SIM_WIDTH + 10
slider_width = 85
slider_height = 18
label_height = 18
section_height = HEIGHT // 4 - 10

sliders = {}
labels = {}
physics_sliders = {}
physics_labels = {}

def create_color_section(color, color_display, section_index):
    y_start = section_index * section_height + 10
    
    pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect((col1_x, y_start), (PANEL_WIDTH - 20, 22)),
        text=f"{color_display}",
        manager=manager
    )
    
    row1_y = y_start + 25
    colors_short = [("red", "Red"), ("yellow", "Yel"), ("green", "Grn"), ("blue", "Blu")]
    
    for i, (target_color, target_short) in enumerate(colors_short):
        key = f"{color}_{target_color}"
        x = col1_x + i * (slider_width + 5)
        
        labels[key] = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect((x, row1_y), (slider_width, label_height)),
            text=f"->{target_short}: {params[key]:.2f}",
            manager=manager
        )
        sliders[key] = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect((x, row1_y + label_height), (slider_width, slider_height)),
            start_value=params[key],
            value_range=(-1.0, 1.0),
            manager=manager
        )
    
    row2_y = row1_y + label_height + slider_height + 10
    physics_info = [
        ("range", "Rng", 50, 200, 0),
        ("damping", "Dmp", 0.1, 0.99, 2),
        ("force", "Frc", 0.1, 3.0, 1),
        ("count", "Cnt", 10, 150, 0),
    ]
    
    for i, (phys_type, phys_short, min_val, max_val, decimals) in enumerate(physics_info):
        key = f"{color}_{phys_type}"
        x = col1_x + i * (slider_width + 5)
        
        if decimals == 0:
            label_text = f"{phys_short}:{int(physics[key])}"
        elif decimals == 1:
            label_text = f"{phys_short}:{physics[key]:.1f}"
        else:
            label_text = f"{phys_short}:{physics[key]:.2f}"
        
        physics_labels[key] = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect((x, row2_y), (slider_width, label_height)),
            text=label_text,
            manager=manager
        )
        physics_sliders[key] = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect((x, row2_y + label_height), (slider_width, slider_height)),
            start_value=physics[key],
            value_range=(min_val, max_val),
            manager=manager
        )
    
    row3_y = row2_y + label_height + slider_height + 5
    repel_info = [
        ("repel_range", "RepRng", 5, 50, 0),
        ("repel_force", "RepFrc", 0.0, 2.0, 2),
    ]
    
    for i, (phys_type, phys_short, min_val, max_val, decimals) in enumerate(repel_info):
        key = f"{color}_{phys_type}"
        x = col1_x + i * (slider_width + 5)
        
        if decimals == 0:
            label_text = f"{phys_short}:{int(physics[key])}"
        else:
            label_text = f"{phys_short}:{physics[key]:.2f}"
        
        physics_labels[key] = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect((x, row3_y), (slider_width, label_height)),
            text=label_text,
            manager=manager
        )
        physics_sliders[key] = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect((x, row3_y + label_height), (slider_width, slider_height)),
            start_value=physics[key],
            value_range=(min_val, max_val),
            manager=manager
        )
    
    row4_y = row3_y + label_height + slider_height + 5
    wall_info = [
        ("wall_range", "WallRng", 10, 100, 0),
        ("wall_force", "WallFrc", 0.0, 1.0, 2),
    ]
    
    for i, (phys_type, phys_short, min_val, max_val, decimals) in enumerate(wall_info):
        key = f"{color}_{phys_type}"
        x = col1_x + i * (slider_width + 5)
        
        if decimals == 0:
            label_text = f"{phys_short}:{int(physics[key])}"
        else:
            label_text = f"{phys_short}:{physics[key]:.2f}"
        
        physics_labels[key] = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect((x, row4_y), (slider_width, label_height)),
            text=label_text,
            manager=manager
        )
        physics_sliders[key] = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect((x, row4_y + label_height), (slider_width, slider_height)),
            start_value=physics[key],
            value_range=(min_val, max_val),
            manager=manager
        )

create_color_section("red", "RED", 0)
create_color_section("yellow", "YELLOW", 1)
create_color_section("green", "GREEN", 2)
create_color_section("blue", "BLUE", 3)

button_width = 90
button_height = 30
button_y = HEIGHT - 45
button_gap = 5

reset_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((col1_x, button_y), (button_width, button_height)),
    text="Reset",
    manager=manager
)

randomize_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((col1_x + button_width + button_gap, button_y), (button_width, button_height)),
    text="Randomize",
    manager=manager
)

zero_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((col1_x + 2*(button_width + button_gap), button_y), (button_width, button_height)),
    text="Zero All",
    manager=manager
)

save_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((col1_x + 3*(button_width + button_gap), button_y), (button_width, button_height)),
    text="Save...",
    manager=manager
)

button_y2 = button_y - 35

load_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((col1_x + 3*(button_width + button_gap), button_y2), (button_width, button_height)),
    text="Load...",
    manager=manager
)

PRESETS_FILE = "particle_life_presets.json"
NUM_SLOTS = 10

DEFAULT_PRESET = {
    "params": {
        "red_red": -0.10, "red_yellow": 0.50, "red_green": 0.0, "red_blue": -0.30,
        "yellow_red": -0.30, "yellow_yellow": -0.10, "yellow_green": 0.50, "yellow_blue": 0.0,
        "green_red": 0.0, "green_yellow": -0.30, "green_green": -0.10, "green_blue": 0.50,
        "blue_red": 0.50, "blue_yellow": 0.0, "blue_green": -0.30, "blue_blue": -0.10,
    },
    "physics": {
        "red_range": 150, "red_damping": 0.9, "red_force": 2.0, "red_count": 60,
        "red_repel_range": 25, "red_repel_force": 1.0, "red_wall_range": 50, "red_wall_force": 0.5,
        "yellow_range": 120, "yellow_damping": 0.7, "yellow_force": 1.5, "yellow_count": 80,
        "yellow_repel_range": 20, "yellow_repel_force": 0.8, "yellow_wall_range": 50, "yellow_wall_force": 0.5,
        "green_range": 100, "green_damping": 0.5, "green_force": 1.0, "green_count": 100,
        "green_repel_range": 15, "green_repel_force": 0.5, "green_wall_range": 50, "green_wall_force": 0.5,
        "blue_range": 80, "blue_damping": 0.3, "blue_force": 0.8, "blue_count": 120,
        "blue_repel_range": 10, "blue_repel_force": 0.3, "blue_wall_range": 50, "blue_wall_force": 0.5,
    }
}

def load_presets_file():
    if os.path.exists(PRESETS_FILE):
        try:
            with open(PRESETS_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    presets = {str(i): None for i in range(1, NUM_SLOTS + 1)}
    presets["1"] = DEFAULT_PRESET
    return presets

def save_presets_file(presets):
    with open(PRESETS_FILE, 'w') as f:
        json.dump(presets, f, indent=2)

presets_data = load_presets_file()

save_window = None
load_window = None
slot_buttons = []

def create_save_window():
    global save_window, slot_buttons
    slot_buttons = []
    
    window_width = 300
    window_height = 380
    window_x = SIM_WIDTH + (PANEL_WIDTH - window_width) // 2
    window_y = (HEIGHT - window_height) // 2
    
    save_window = pygame_gui.elements.UIWindow(
        rect=pygame.Rect((window_x, window_y), (window_width, window_height)),
        manager=manager,
        window_display_title="Save to Slot"
    )
    
    for i in range(1, NUM_SLOTS + 1):
        slot_name = f"Slot {i}"
        if presets_data.get(str(i)):
            slot_name = "Overwrite"
        
        btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((10, 10 + (i-1) * 32), (260, 28)),
            text=slot_name,
            manager=manager,
            container=save_window
        )
        slot_buttons.append(("save", i, btn))

def create_load_window():
    global load_window, slot_buttons
    slot_buttons = []
    
    window_width = 300
    window_height = 380
    window_x = SIM_WIDTH + (PANEL_WIDTH - window_width) // 2
    window_y = (HEIGHT - window_height) // 2
    
    load_window = pygame_gui.elements.UIWindow(
        rect=pygame.Rect((window_x, window_y), (window_width, window_height)),
        manager=manager,
        window_display_title="Load from Slot"
    )
    
    for i in range(1, NUM_SLOTS + 1):
        if presets_data.get(str(i)):
            slot_name = f"Slot {i}"
            enabled = True
        else:
            slot_name = f"Slot {i} (empty)"
            enabled = False
        
        btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((10, 10 + (i-1) * 32), (260, 28)),
            text=slot_name,
            manager=manager,
            container=load_window
        )
        if not enabled:
            btn.disable()
        slot_buttons.append(("load", i, btn))

def save_to_slot(slot_num):
    global presets_data
    presets_data[str(slot_num)] = {
        "params": params.copy(),
        "physics": physics.copy()
    }
    save_presets_file(presets_data)
    print(f"Saved to slot {slot_num}")

def load_from_slot(slot_num):
    global params, physics
    data = presets_data.get(str(slot_num))
    if data:
        for key in params:
            if key in data["params"]:
                params[key] = data["params"][key]
        for key in physics:
            if key in data["physics"]:
                physics[key] = data["physics"][key]
        update_all_sliders()
        reset_particles()
        print(f"Loaded from slot {slot_num}")

def update_all_sliders():
    for key in params:
        sliders[key].set_current_value(params[key])
        parts = key.split("_")
        target_short = parts[1][:3].capitalize()
        labels[key].set_text(f"->{target_short}: {params[key]:.2f}")
    
    for key in physics:
        physics_sliders[key].set_current_value(physics[key])
        parts = key.split("_")
        phys_type = "_".join(parts[1:])
        if phys_type == "range":
            physics_labels[key].set_text(f"Rng:{int(physics[key])}")
        elif phys_type == "damping":
            physics_labels[key].set_text(f"Dmp:{physics[key]:.2f}")
        elif phys_type == "force":
            physics_labels[key].set_text(f"Frc:{physics[key]:.1f}")
        elif phys_type == "count":
            physics_labels[key].set_text(f"Cnt:{int(physics[key])}")
        elif phys_type == "repel_range":
            physics_labels[key].set_text(f"RepRng:{int(physics[key])}")
        elif phys_type == "repel_force":
            physics_labels[key].set_text(f"RepFrc:{physics[key]:.2f}")
        elif phys_type == "wall_range":
            physics_labels[key].set_text(f"WallRng:{int(physics[key])}")
        elif phys_type == "wall_force":
            physics_labels[key].set_text(f"WallFrc:{physics[key]:.2f}")

def randomize_all():
    for key in params:
        params[key] = random.uniform(-1.0, 1.0)
    
    for color in ["red", "yellow", "green", "blue"]:
        physics[f"{color}_range"] = random.uniform(50, 200)
        physics[f"{color}_damping"] = random.uniform(0.1, 0.99)
        physics[f"{color}_force"] = random.uniform(0.1, 3.0)
        physics[f"{color}_count"] = random.uniform(10, 150)
        physics[f"{color}_repel_range"] = random.uniform(5, 50)
        physics[f"{color}_repel_force"] = random.uniform(0.0, 2.0)
        physics[f"{color}_wall_range"] = random.uniform(10, 100)
        physics[f"{color}_wall_force"] = random.uniform(0.0, 1.0)
    
    update_all_sliders()
    reset_particles()

def zero_all():
    for key in params:
        params[key] = 0.0
    
    for color in ["red", "yellow", "green", "blue"]:
        physics[f"{color}_range"] = physics_defaults["range"]
        physics[f"{color}_damping"] = physics_defaults["damping"]
        physics[f"{color}_force"] = physics_defaults["force"]
        physics[f"{color}_count"] = physics_defaults["count"]
        physics[f"{color}_repel_range"] = physics_defaults["repel_range"]
        physics[f"{color}_repel_force"] = physics_defaults["repel_force"]
        physics[f"{color}_wall_range"] = physics_defaults["wall_range"]
        physics[f"{color}_wall_force"] = physics_defaults["wall_force"]
    
    update_all_sliders()
    reset_particles()

red = create(int(physics["red_count"]), "red")
yellow = create(int(physics["yellow_count"]), "yellow")
green = create(int(physics["green_count"]), "green")
blue = create(int(physics["blue_count"]), "blue")

clock = pygame.time.Clock()
run = True

while run:
    time_delta = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            run = False

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == reset_button:
                reset_particles()
            elif event.ui_element == randomize_button:
                randomize_all()
            elif event.ui_element == zero_button:
                zero_all()
            elif event.ui_element == save_button:
                create_save_window()
            elif event.ui_element == load_button:
                create_load_window()
            else:
                for action, slot_num, btn in slot_buttons:
                    if event.ui_element == btn:
                        if action == "save":
                            save_to_slot(slot_num)
                            if save_window:
                                save_window.kill()
                                save_window = None
                        elif action == "load":
                            load_from_slot(slot_num)
                            if load_window:
                                load_window.kill()
                                load_window = None
                        slot_buttons.clear()
                        break

        if event.type == pygame_gui.UI_HORIZONTAL_SLIDER_MOVED:
            for key in sliders:
                if event.ui_element == sliders[key]:
                    params[key] = event.value
                    parts = key.split("_")
                    target_short = parts[1][:3].capitalize()
                    labels[key].set_text(f"->{target_short}: {event.value:.2f}")
                    break
            
            for key in physics_sliders:
                if event.ui_element == physics_sliders[key]:
                    physics[key] = event.value
                    parts = key.split("_")
                    phys_type = "_".join(parts[1:])
                    if phys_type == "range":
                        physics_labels[key].set_text(f"Rng:{int(event.value)}")
                    elif phys_type == "damping":
                        physics_labels[key].set_text(f"Dmp:{event.value:.2f}")
                    elif phys_type == "force":
                        physics_labels[key].set_text(f"Frc:{event.value:.1f}")
                    elif phys_type == "count":
                        physics_labels[key].set_text(f"Cnt:{int(event.value)}")
                    elif phys_type == "repel_range":
                        physics_labels[key].set_text(f"RepRng:{int(event.value)}")
                    elif phys_type == "repel_force":
                        physics_labels[key].set_text(f"RepFrc:{event.value:.2f}")
                    elif phys_type == "wall_range":
                        physics_labels[key].set_text(f"WallRng:{int(event.value)}")
                    elif phys_type == "wall_force":
                        physics_labels[key].set_text(f"WallFrc:{event.value:.2f}")
                    break

        manager.process_events(event)

    manager.update(time_delta)

    window.fill((0, 0, 0), (0, 0, SIM_WIDTH, HEIGHT))
    pygame.draw.rect(window, (40, 40, 40), panel_rect)
    
    for i in range(1, 4):
        y = i * section_height
        pygame.draw.line(window, (80, 80, 80), (SIM_WIDTH, y), (SCREEN_WIDTH, y), 1)

    rule(red, red, params["red_red"], "red")
    rule(red, yellow, params["red_yellow"], "red")
    rule(red, green, params["red_green"], "red")
    rule(red, blue, params["red_blue"], "red")
    
    rule(yellow, red, params["yellow_red"], "yellow")
    rule(yellow, yellow, params["yellow_yellow"], "yellow")
    rule(yellow, green, params["yellow_green"], "yellow")
    rule(yellow, blue, params["yellow_blue"], "yellow")
    
    rule(green, red, params["green_red"], "green")
    rule(green, yellow, params["green_yellow"], "green")
    rule(green, green, params["green_green"], "green")
    rule(green, blue, params["green_blue"], "green")
    
    rule(blue, red, params["blue_red"], "blue")
    rule(blue, yellow, params["blue_yellow"], "blue")
    rule(blue, green, params["blue_green"], "blue")
    rule(blue, blue, params["blue_blue"], "blue")

    for a in atoms:
        draw(window, a["x"], a["y"], a["color"], 3)

    manager.draw_ui(window)

    pygame.display.flip()

pygame.quit()