# iPhone YouTube Audio Shortcut (MP3 / WAV)

Download audio (songs, music, background music) from any YouTube video directly on your iPhone as **MP3 (best quality with cover art & metadata)** or **WAV (uncompressed)**.

Choose the setup that fits you best:
- **Option A — Zero-App Shortcut (Cloud API):** End users need **zero extra apps** (no `a-Shell`, no terminal). Just point the Shortcut at your own free hosted backend (1-click Render deploy included) and share your iCloud Shortcut link.
- **Option B — 100% Local on iPhone (`a-Shell`):** No server needed, runs completely locally on your iPhone using `a-Shell` + `yt-dlp` + `ffmpeg`.

---

## Option A: Zero-App Shortcut (Self-Hosted Backend)

> Ideal if you want to share a **1-tap iCloud Shortcut** with friends/users who don't want to install `a-Shell` or touch any terminal.

### 1. Deploy the Backend (Free on Render)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Abhishek102590/iphone-youtube-audio-shortcut)

Or run locally / on any Docker host:
```bash
cd server
docker build -t youtube-audio-api .
docker run -p 8000:8000 youtube-audio-api
```

**API Endpoint:**
`GET /download?url=<YOUTUBE_URL>&format=mp3` *(or `format=wav`)*

### 2. Create the iPhone Shortcut (No Extra Apps)
1. Open **Shortcuts** → tap **`+`** → rename to `YouTube Audio`.
2. Tap **`ⓘ`** → turn ON **Show in Share Sheet** → tap **Done**.
3. In the top block (`Receive Anything input from Share Sheet`):
   - Tap **`Anything`** → **Clear** → select **URLs** → **Done**.
   - Tap **`Continue`** (next to `If there's no input:`) → select **`Get Clipboard`**.
4. Add **URL Encode** (`Shortcut Input`).
5. Add **Choose from Menu** (`Select Audio Format`):
   - **MP3 (Best Quality)**:
     - Add **Get Contents of URL**:
       `https://YOUR-SERVER-URL.onrender.com/download?url=[URL Encoded Text]&format=mp3`
     - Add **Save File** (saves directly to **Files** / **iCloud Drive**).
   - **WAV (Uncompressed)**:
     - Add **Get Contents of URL**:
       `https://YOUR-SERVER-URL.onrender.com/download?url=[URL Encoded Text]&format=wav`
     - Add **Save File**.
6. *(Optional)* Add **Show Notification** after **End Menu**: `Download complete!`

Once created on your iPhone, tap **Share → Copy iCloud Link** to share your 1-tap installer!

---

## Option B: 100% Local on iPhone (`a-Shell`, No Server)

> Ideal for personal use—runs directly on your iPhone's own IP, never sleeps, and has no server limits.

### 1. One-Time Setup
1. Install full **a-Shell** from the App Store *(not "a-Shell mini", which lacks `ffmpeg`)*.
2. Open **a-Shell** and run:
   ```sh
   pip install yt-dlp
   ```

### 2. Create the Shortcut
1. Open **Shortcuts** → tap **`+`** → rename to `YouTube Audio`.
2. Tap **`ⓘ`** → turn ON **Show in Share Sheet** → tap **Done**.
3. In the top block:
   - Tap **`Anything`** → **Clear** → select **URLs** → **Done**.
   - Tap **`Continue`** (next to `If there's no input:`) → select **`Get Clipboard`**.
4. Add **Choose from Menu** (`Select Audio Format`):
   - `MP3 (Best Quality)`
   - `WAV (Uncompressed)`
5. Under **`MP3 (Best Quality)`**, add **a-Shell → Execute Command** (insert **`Shortcut Input`** between the last two `""`):
   ```sh
   yt-dlp -f "bestaudio/best" -x --audio-format mp3 --audio-quality 0 --embed-thumbnail --add-metadata -o "$HOME/Documents/YT_Audio/%(title)s.%(ext)s" "[Shortcut Input]"
   ```
6. Under **`WAV (Uncompressed)`**, add **a-Shell → Execute Command** (insert **`Shortcut Input`** between the last two `""`):
   ```sh
   yt-dlp -f "bestaudio/best" -x --audio-format wav --audio-quality 0 --add-metadata -o "$HOME/Documents/YT_Audio/%(title)s.%(ext)s" "[Shortcut Input]"
   ```
7. Below **End Menu**, add **Show Notification**:
   `Download complete! Open Files → On My iPhone → a-Shell → YT_Audio`

### 3. Useful `yt-dlp` Variations
- **Single song from a Mix/Playlist link:** add `--no-playlist` right after `yt-dlp`.
- **Fastest native audio (`.m4a`, no re-encoding):**
  ```sh
  yt-dlp -f "bestaudio[ext=m4a]/bestaudio" -x --audio-format m4a --embed-thumbnail --add-metadata -o "$HOME/Documents/YT_Audio/%(title)s.%(ext)s" "[Shortcut Input]"
  ```
- **Download a specific clip (e.g. `0:30` to `1:45`):** add `--download-sections "*0:30-1:45"`.
- **Full playlist into its own folder:**
  ```sh
  yt-dlp --yes-playlist -f "bestaudio/best" -x --audio-format mp3 --audio-quality 0 --embed-thumbnail --add-metadata -o "$HOME/Documents/YT_Audio/%(playlist_title)s/%(playlist_index)s - %(title)s.%(ext)s" "[Shortcut Input]"
  ```

---

## Troubleshooting

| Issue | Fix |
| :--- | :--- |
| **Downloads fail / `HTTP Error 403`** | Update `yt-dlp` (`pip install -U yt-dlp` in a-Shell, or redeploy the Docker server). |
| **`Operation not permitted` on `/Documents/...`** | Ensure the path starts with `$HOME/Documents/YT_Audio/...` (not `/Documents/...`). |
| **`a-Shell` command fails with `&&`** | `a-Shell`'s `Execute Command` does not support `&&`. Keep it as a single `yt-dlp` command (`yt-dlp` creates `YT_Audio` automatically). |
| **`ffmpeg not found` in a-Shell** | Use full **a-Shell**, not *a-Shell mini*. |
| **Debug `a-Shell` output** | Tap `>` on **Execute Command** and turn ON **Open a-Shell**, or add **Quick Look** right after it. |

---

## Disclaimer

This project is intended strictly for **personal, educational, and non-infringing use** (such as downloading royalty-free background music, Creative Commons audio, public domain material, or your own uploaded content). Users are solely responsible for complying with applicable copyright laws and YouTube's Terms of Service.

---

## License

MIT — see [LICENSE](LICENSE).
