# 🌿 ScikitGuy Lakeside 

## 👾 More Creative Coding

Turning caffeine into code ☕ and algorithms into art 🌀

If you enjoyed this project, follow **The Scikit Guy** for more creative coding, Python animations, AI experiments and interesting tech stories.

📸 [Instagram](https://www.instagram.com/the._.scikitguy/)  
🎥 [YouTube](https://www.youtube.com/channel/UCneZjwOaKmDyT4mtD1EdvJQ)  
💻 [GitHub](https://github.com/TheScikitGuy) 

⭐ If you liked this project, consider giving it a star!

Made with curiosity, caffeine & a few bugs. 🐛

**One willow tree. Three seasons. 24 seconds of Python.**

Watch a swing sway over the lake as summer greens turn to autumn gold and snow settles on the shore. Look closely for a fish jumping out of the water.

Python draws every frame with NumPy and Pillow. The animation runs in its own desktop window, with no image downloads, VS Code extension or cursor setup.

## ▶️ Run it on your computer

1. Install [Python 3.10 or newer](https://www.python.org/downloads/) with Tkinter.
2. On this GitHub page, click **Code → Download ZIP**.
3. Extract the ZIP. Open the folder containing both `lakeside.py` and `requirements.txt`.
4. Open a terminal in that folder and run the commands for your system.

### Windows

In File Explorer, click the folder’s address bar, type `cmd` and press **Enter**.

```bat
py -m pip install -r requirements.txt
py lakeside.py
```

If Windows doesn’t recognize `py`, try `python` in both commands.

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 lakeside.py
```

**Press Esc** in the animation window to close it. The scene loops until you exit.

Next time, just run `py lakeside.py` on Windows. On macOS or Linux, run `.venv/bin/python lakeside.py` from the project folder.

## 🎨 Change the look

Add either option after `lakeside.py`. You can also combine them.

| Option | What changes |
| --- | --- |
| `--square` | Switches from round dots to square pixels |
| `--clean` | Hides the Instagram handle and live readings |

For example, run `py lakeside.py --square --clean` on Windows or `python3 lakeside.py --square --clean` in the activated environment on macOS or Linux.

## 🎬 Save a video (optional)

For MP4 export only, install [FFmpeg](https://ffmpeg.org/download.html) with libx264 and make sure `ffmpeg -version` works in your terminal.

```bash
py lakeside.py --export Lakeside.mp4
```

On macOS or Linux, use `python3` instead of `py` in the activated environment.

This saves a **silent 24-second MP4 at 1080 × 1296 and 30 fps** in the current folder. Choose a new filename to keep an earlier export. FFmpeg overwrites the same filename without asking.

## Quick fixes

- **Can’t find lakeside.py or requirements.txt?** Extract the ZIP first, then open the terminal in the folder where you see both files.
- **Missing NumPy or PIL?** Repeat the install command using the same Python environment you use to launch the animation.
- **Missing Tkinter?** Run `py -m tkinter` on Windows or `python3 -m tkinter` on macOS or Linux. A small test window should appear. On Ubuntu or Debian, install Tkinter with `sudo apt install python3-tk`.
- **No display available?** Run the preview on a computer with a desktop. The MP4 export also works without a display.

---

Made by **[The Scikit Guy](https://www.instagram.com/the._.scikitguy/)** 👾  
Turning caffeine into code ☕ & algorithms into art 🌀
