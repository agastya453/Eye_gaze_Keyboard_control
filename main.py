import cv2
import numpy as np
import dlib
from math import hypot
import time
import os
import pyautogui
import pygetwindow as gw
import pyperclip
from textblob import TextBlob

# Disable PyAutoGUI fail-safe
pyautogui.FAILSAFE = False

# ---- Imports ----
from keyboard import keyboard, keys_set, control_keys, letter
try:
    from make_sounds import sound
except:
    sound = None

# ---------- CONFIG ----------
FPS = 30
SMOOTHING = 0.2
GAIN = 2.5
CURSOR_RADIUS = 10
BLINK_RATIO_THRESHOLD = 5.4
BLINK_HOLD_FRAMES = 3
CLICK_COOLDOWN = 20
DWELL_FRAMES = 120  # 4 seconds

# ---------- INIT ----------
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FPS, FPS)
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
font = cv2.FONT_HERSHEY_SIMPLEX

cursor_x, cursor_y = 350, 200
blink_frames = 0
cooldown = 0
typed_text = ""
dwell_target = None
dwell_counter = 0
caps_on = True  # 👈 start with CAPS ON by default

# --- Launch Notepad ---
os.system("start notepad")
time.sleep(2)
print("[INFO] Eye + Head Controlled Keyboard ready for Notepad input!")

# ---------- HELPERS ----------
def focus_notepad():
    try:
        wins = gw.getWindowsWithTitle("Notepad")
        if not wins:
            os.system("start notepad")
            time.sleep(1.5)
            wins = gw.getWindowsWithTitle("Notepad")
        win = wins[0]
        if hasattr(win, "activate"):
            win.activate()
        elif hasattr(win, "restore"):
            win.restore()
        time.sleep(0.3)
        print("[INFO] Focused Notepad window.")
    except Exception as e:
        print(f"[WARN] Could not focus Notepad: {e}")

def midpoint(p1, p2):
    return int((p1.x + p2.x) / 2), int((p1.y + p2.y) / 2)

def get_eye_points(eye_points, landmarks):
    return np.array([(landmarks.part(p).x, landmarks.part(p).y) for p in eye_points], np.int32)

def get_blink_ratio(eye_points, landmarks):
    left = (landmarks.part(eye_points[0]).x, landmarks.part(eye_points[0]).y)
    right = (landmarks.part(eye_points[3]).x, landmarks.part(eye_points[3]).y)
    top = midpoint(landmarks.part(eye_points[1]), landmarks.part(eye_points[2]))
    bottom = midpoint(landmarks.part(eye_points[5]), landmarks.part(eye_points[4]))
    hor = hypot(left[0] - right[0], left[1] - right[1])
    ver = hypot(top[0] - bottom[0], top[1] - bottom[1])
    return hor / (ver + 1e-6)

def handle_control_key(key):
    global typed_text, caps_on
    focus_notepad()
    time.sleep(0.25)

    if key == "CLR":
        typed_text = ""
        pyautogui.hotkey("ctrl", "a")
        pyautogui.press("backspace")
        print("[ACTION] Cleared Notepad window.")

    elif key == "DEL":
        if typed_text:
            typed_text = typed_text[:-1]
        pyautogui.press("backspace")
        print("[ACTION] Deleted last character.")

    elif key == "TB":
        pyautogui.press("tab")
        print("[ACTION] Inserted tab space.")

    elif key == "ENT":
        pyautogui.press("enter")
        typed_text += "\n"
        print("[ACTION] New line added (Enter).")

    elif key == "SPACE":
        pyautogui.press("space")
        print("[ACTION] Added space.")

    elif key == "CP":
        words = typed_text.strip().split()
        last_word = words[-1] if words else "SAMPLE"
        pyperclip.copy(last_word)
        print(f"[ACTION] Copied word: '{last_word}'")

    elif key == "PAS":
        clip_text = pyperclip.paste()
        if not clip_text.strip():
            clip_text = "PASTE_TEST"
        pyautogui.typewrite(clip_text)
        print(f"[ACTION] Pasted: '{clip_text}'")

    elif key == "CPS":
        caps_on = not caps_on
        state = "ON" if caps_on else "off"
        print(f"[ACTION] Caps Lock toggled {state}.")

    if sound:
        try:
            sound.play()
        except Exception:
            pass

# ---------- MAIN LOOP ----------
while True:
    ret, frame = cap.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)
    frame_h, frame_w = frame.shape[:2]
    kb_h, kb_w = keyboard.shape[:2]
    keyboard[:] = (0, 0, 0)

    hovered_char = None
    blink_ratio = 0

    if faces:
        landmarks = predictor(gray, faces[0])

        left_eye = get_eye_points([36, 37, 38, 39, 40, 41], landmarks)
        right_eye = get_eye_points([42, 43, 44, 45, 46, 47], landmarks)
        cv2.polylines(frame, [left_eye], True, (0, 255, 0), 2)
        cv2.polylines(frame, [right_eye], True, (0, 255, 0), 2)

        nose = landmarks.part(30)
        offset_x = (nose.x - frame_w / 2) / (frame_w / 2)
        offset_y = (nose.y - frame_h / 2) / (frame_h / 2)
        target_x = int(kb_w / 2 + offset_x * (kb_w / 2) * GAIN)
        target_y = int(kb_h / 2 + offset_y * (kb_h / 2) * GAIN)
        target_x = np.clip(target_x, 0, kb_w - 1)
        target_y = np.clip(target_y, 0, kb_h - 1)
        cursor_x = int(cursor_x + (target_x - cursor_x) * SMOOTHING)
        cursor_y = int(cursor_y + (target_y - cursor_y) * SMOOTHING)

        TILE_W, TILE_H = 70, 70
        COLS, ROWS = 7, 6
        col = int(cursor_x // TILE_W)
        row = int(cursor_y // TILE_H)
        col = max(0, min(COLS - 1, col))
        row = max(0, min(ROWS - 1, row))
        idx = row * COLS + col

        if idx in keys_set:
            hovered_char = keys_set[idx]
        elif idx in control_keys:
            hovered_char = control_keys[idx]

        left_br = get_blink_ratio([36, 37, 38, 39, 40, 41], landmarks)
        right_br = get_blink_ratio([42, 43, 44, 45, 46, 47], landmarks)
        blink_ratio = (left_br + right_br) / 2

        if blink_ratio > BLINK_RATIO_THRESHOLD and cooldown == 0:
            blink_frames += 1
            cv2.putText(frame, "BLINKING", (20, 60), font, 0.8, (0, 0, 255), 2)
            if blink_frames >= BLINK_HOLD_FRAMES:
                focus_notepad()
                if hovered_char:
                    if hovered_char in control_keys.values():
                        handle_control_key(hovered_char)
                    else:
                        char_to_type = hovered_char if caps_on else hovered_char.lower()
                        typed_text += char_to_type
                        pyautogui.typewrite(char_to_type)
                        if sound:
                            try:
                                sound.play()
                            except:
                                pass
                        # turn off caps after one letter if desired
                        if caps_on and hovered_char.isalpha():
                            caps_on = False
                            print("[INFO] Caps turned off after one letter.")
                cooldown = CLICK_COOLDOWN
                blink_frames = 0
        else:
            blink_frames = 0

        if hovered_char == dwell_target:
            dwell_counter += 1
        else:
            dwell_target = hovered_char
            dwell_counter = 0

        if dwell_counter >= DWELL_FRAMES and cooldown == 0 and hovered_char:
            focus_notepad()
            if hovered_char in control_keys.values():
                handle_control_key(hovered_char)
            else:
                char_to_type = hovered_char if caps_on else hovered_char.lower()
                typed_text += char_to_type
                pyautogui.typewrite(char_to_type)
                if sound:
                    try:
                        sound.play()
                    except:
                        pass
                if caps_on and hovered_char.isalpha():
                    caps_on = False
                    print("[INFO] Caps turned off after one letter.")
            print(f"[DWELL CLICK] {hovered_char}")
            cooldown = CLICK_COOLDOWN
            dwell_counter = 0

    if cooldown > 0:
        cooldown -= 1

    for i, k in keys_set.items():
        letter(i, k, highlight=(hovered_char == k))
    for i, k in control_keys.items():
        letter(i, k, highlight=(hovered_char == k))

    cv2.circle(keyboard, (cursor_x, cursor_y), CURSOR_RADIUS, (0, 255, 0), -1)
    cv2.putText(frame, f"Hover: {hovered_char or '-'}", (10, 30), font, 0.8, (0, 255, 0), 2)
    cv2.putText(frame, f"Typed: {typed_text[-40:]}", (10, frame_h - 20), font, 1, (0, 255, 255), 2)
    cv2.putText(frame, f"CAPS: {'ON' if caps_on else 'off'}", (450, 30), font, 0.7, (0, 255, 255), 2)

    cv2.imshow("Camera", frame)
    cv2.imshow("Keyboard", keyboard)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
