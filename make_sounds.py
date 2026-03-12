import pyglet

try:
    sound = pyglet.media.load("sound.wav", streaming=False)
    left_sound = pyglet.media.load("left.wav", streaming=False)
    right_sound = pyglet.media.load("right.wav", streaming=False)
except Exception as e:
    print("[WARN] Sound files missing:", e)
