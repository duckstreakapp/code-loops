# code-loops 🦆

The code behind the looping animations on [DuckStreak](https://www.instagram.com/duckstreak/)'s reels. Every folder is one reel: the real program that draws it, runnable as-is.

| Loop | What it is | Run |
|---|---|---|
| [ascii/christmas-tree](ascii/christmas-tree) | A Christmas tree that grows, spins and lights up, drawn in ASCII dots with NumPy | `python3 tree.py 15 frame.png` |

## Run any loop

```bash
pip install -r requirements.txt
cd ascii/christmas-tree
python3 tree.py 15             # print the frame at 15 s as ASCII
python3 tree.py 15 frame.png   # save it as an image
```

## Folders

- `ascii/`: pictures made of characters and dots
- more kinds (sorting, terminal, systems) arrive with each new reel

🔥 Learn a little code every day and keep your streak: follow [@duckstreak](https://www.instagram.com/duckstreak/) on Instagram and [@duckstreakapp](https://www.tiktok.com/@duckstreakapp) on TikTok.

Code is MIT licensed. Rudy, our duck (including `rudy_points.npz`), is © DuckStreak, all rights reserved; use it only to run these demos.
