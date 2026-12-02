# ASCII Christmas tree

![The tree growing and spinning](preview.gif)

A Christmas tree drawn in Python with NumPy: branches grow from the bottom up, then the trunk, the garland, the baubles, the lights, the presents and the star arrive, and the whole tree spins once every 20 seconds. Each frame is a 120 × 144 grid of cells; every 3D point is rotated, projected and dropped into its cell, and the cell's brightness picks a character from ` .:-=+*#%@`.

```bash
python3 tree.py --gif tree.gif  # the whole 20 s loop as a GIF (about 20 s to make)
python3 tree.py 12.5            # print the frame at 12.5 s
python3 tree.py 12.5 frame.png  # save it as dots (needs Pillow)
python3 tree.py --hud           # counters for every frame, 30 fps
```

Try changing `HELLO` at the top for your own greeting, or `SPIN` to make it turn faster.

From the reel: *An ASCII Christmas tree, drawn in Python* by [@duckstreak](https://www.instagram.com/duckstreak/).
