import cv2
import numpy as np

# --- Gradient background (deep blue → violet) ---
keyboard = np.zeros((480, 700, 3), np.uint8)
for y in range(keyboard.shape[0]):
    r = int(80 + (y / keyboard.shape[0]) * 100)
    g = int(50 + (y / keyboard.shape[0]) * 70)
    b = int(180 + (y / keyboard.shape[0]) * 40)
    keyboard[y, :, :] = (b, g, r)

# --- Key Layout ---
keys_set = {
    0: "Q", 1: "W", 2: "E", 3: "R", 4: "T",
    5: "Y", 6: "U", 7: "I", 8: "O", 9: "P",
    10: "A", 11: "S", 12: "D", 13: "F", 14: "G",
    15: "H", 16: "J", 17: "K", 18: "L", 19: "Z",
    20: "X", 21: "C", 22: "V", 23: "B", 24: "N",
    25: "M", 26: " "
}

control_keys = {
    27: "CP",
    28: "PAS",
    29: "TB",
    30: "CLR",
    31: "DEL",
    32: "ENT",
    33: "CPS"  # 👈 new CAPS LOCK key
}

# --- Vibrant color palette ---
def get_vibrant_color(index):
    colors = [
        (0, 255, 255),    # cyan
        (0, 128, 255),    # bright blue
        (0, 255, 128),    # spring green
        (255, 128, 0),    # orange
        (255, 0, 127),    # hot pink
        (127, 0, 255),    # purple
        (0, 255, 64),     # neon green
        (255, 255, 0),    # yellow
        (255, 51, 51),    # red
        (51, 255, 204)    # aqua
    ]
    return colors[index % len(colors)]


def letter(index, text, highlight=False):
    rows, cols = 6, 7
    width, height = 70, 70
    border_thickness = 3
    font = cv2.FONT_HERSHEY_PLAIN
    font_scale = 2
    font_thickness = 2

    row = index // cols
    col = index % cols
    x, y = col * width, row * height

    base_color = get_vibrant_color(index)

    # --- Glossy tile effect ---
    overlay = keyboard.copy()
    cv2.rectangle(overlay, (x, y), (x + width, y + height), base_color, -1)
    alpha = 0.75 if not highlight else 0.95
    cv2.addWeighted(overlay, alpha, keyboard, 1 - alpha, 0, keyboard)

    # --- Dark border ---
    cv2.rectangle(keyboard, (x, y), (x + width, y + height), (15, 15, 15), border_thickness)

    # --- Highlight Glow ---
    if highlight:
        cv2.rectangle(keyboard, (x - 3, y - 3), (x + width + 3, y + height + 3), (255, 255, 255), 2)

    # --- Centered white text ---
    text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
    w, h = text_size
    text_x = x + (width - w) // 2
    text_y = y + (height + h) // 2
    cv2.putText(keyboard, text, (text_x, text_y), font, font_scale, (255, 255, 255), font_thickness)
