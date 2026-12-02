<p align="center">
  <img src=".github/assets/header.svg" alt="DuckStreak: how software really works, from zero" width="100%">
</p>

<h2 align="center">🎞️ code-loops</h2>
<p align="center"><b>The real code behind every looping animation on DuckStreak's reels.</b><br>Every folder is one reel, runnable as-is. 🦆</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-FBD008?style=flat-square&logo=python&logoColor=182031&labelColor=FFF8E1" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-MIT-FBD008?style=flat-square&labelColor=FFF8E1" alt="MIT">
  <a href="https://www.instagram.com/duckstreak/"><img src="https://img.shields.io/badge/watch-@duckstreak-FBD008?style=flat-square&logo=instagram&logoColor=182031&labelColor=FFF8E1" alt="Instagram"></a>
</p>

---

## 🎞️ The loops

<table>
  <tr>
    <td width="240"><a href="ascii/christmas-tree"><img src="ascii/christmas-tree/preview.gif" alt="ASCII Christmas tree" width="240"></a></td>
    <td>
      <h3><a href="ascii/christmas-tree">ASCII Christmas tree</a></h3>
      A tree that grows from the bottom up, gets its garland, baubles, lights, presents and star, and spins once every 20 seconds: about 10,000 dots lit by NumPy.<br><br>
      <code>python3 tree.py --gif tree.gif</code>
    </td>
  </tr>
  <tr>
    <td width="240"><a href="races/quicksort-languages"><img src="races/quicksort-languages/preview.gif" alt="Same quicksort in six languages" width="240"></a></td>
    <td>
      <h3><a href="races/quicksort-languages">Same quicksort, 6 languages</a></h3>
      One quicksort in C, Rust, Go, Java, JavaScript and Python sorts the same million numbers, after a check that every language makes exactly the same swaps.<br><br>
      <code>python3 run.py</code>
    </td>
  </tr>
</table>

More arrive with each new reel: sorting, terminals, systems. ⭐ Star the repo to get them.

## ⚡ Run any loop

```bash
git clone https://github.com/duckstreakapp/code-loops
cd code-loops
pip install -r requirements.txt

cd ascii/christmas-tree
python3 tree.py --gif tree.gif # the whole loop, as an animated GIF
python3 tree.py 15             # the frame at 15 s, printed as ASCII
python3 tree.py 15 frame.png   # the same frame as an image
```

## 🗂️ Folders

| Folder | What lives there |
|---|---|
| `ascii/` | Pictures made of characters and dots |
| `races/` | The same job in several languages or algorithms, timed on one clock |

---

<p align="center"><img src=".github/assets/streak.svg" alt="Keep your streak: 7 days" width="100%"></p>

<p align="center">
<a href="https://www.instagram.com/duckstreak/">Instagram</a> · <a href="https://www.tiktok.com/@duckstreakapp">TikTok</a> · <a href="https://www.youtube.com/@duckstreakapp">YouTube</a></p>

<sub>Code: MIT. Rudy, our duck (including <code>rudy_points.npz</code>), is © DuckStreak, all rights reserved; use it only to run these demos.</sub>
