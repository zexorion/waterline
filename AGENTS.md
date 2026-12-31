# Installing Waterline

Follow these steps when someone asks you to install this theme. It takes two questions and one file copy. Nothing needs to be built, and it works the same on Windows, macOS, and Linux.

## 1. Ask two questions

Ask both together before copying anything. Use your question tool if available so the user can click instead of typing. Don't answer for them, and don't add extra questions.

**Question 1. Which variant of Waterline do you want?** (pick one)

| Option | Description |
| --- | --- |
| Waterline | Monochrome dark with an underwater composer: choppy 3D water crest, volumetric sunbeams, morphing caustics, and looping silver minnows. |
| Waterline Shark | Same underwater composer, plus a Great White Shark that cruises through every 2.5 minutes while the minnows scatter and return. |
| Both | Installs both so you can switch in Appearance. Starts on Waterline. |

**Question 2. Which panels should get the Waterline look?** (pick any)

| Option | Description |
| --- | --- |
| Usage | Compact horizontal monochrome CPU, Memory, and Disk bars with luminance grading. |
| Context | Sleek 4px monochrome context window bar. |
| Limits | Matching 4px monochrome session and weekly quota bars with minimal pace markers. |
| None | Keep T3 Code's default panels. |

If the user already answered one of these, ask only the other one.

## 2. Find the themes folder

- If you have the `t3_theme_read` tool, use the `themesDir` it returns.
- Otherwise use `~/.t3/userdata/themes` (or `$T3CODE_HOME/userdata/themes` when `T3CODE_HOME` is set).

## 3. Copy the files

Pick the folder matching Question 2:

| They picked | Folder |
| --- | --- |
| Usage, Context, and Limits | `all` |
| Usage and Context | `usage-context` |
| Usage and Limits | `usage-limits` |
| Context and Limits | `context-limits` |
| Usage | `usage` |
| Context | `context` |
| Limits | `limits` |
| None | `none` |

Pick the file names matching Question 1:
- **Waterline:** `waterline.json`
- **Waterline Shark:** `waterline-shark.json`
- **Both:** both `waterline.json` and `waterline-shark.json`

macOS, Linux, or WSL:
```sh
panels="all"
files="waterline.json"
dest="${T3CODE_HOME:-$HOME/.t3}/userdata/themes"
mkdir -p "$dest"
for f in $files; do
  cp "themes/$panels/$f" "$dest/"
done
```

Windows PowerShell:
```powershell
$panels = "all"
$files = "waterline.json"
$dest = "$HOME\.t3\userdata\themes"
New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($f in $files) {
  Copy-Item "themes\$panels\$f" $dest -Force
}
```

Leave all other files in that folder alone.

## 4. Turn it on

Use `waterline` for Waterline or Both, and `waterline-shark` for Waterline Shark.

- With `t3_theme_set`: call it with that `themeId`.
- Otherwise ask the user to select **Waterline** (or **Waterline Shark**) in **Settings → Appearance**.

## 5. Tell the user

Keep it short:
- Which variant was installed and which panels were restyled.
- If they picked any panels: open a thread, right-click the thread details card, and tick **Machine load** (Usage), **Context window** (Context), or **Usage limits** (Limits).
- If they installed both: switch anytime in **Settings → Appearance**.

# Editing the theme

Edit `tools/gen_waterline.py` or files in `src/`, then run `python3 tools/gen_waterline.py && python3 tools/build.py`. Do not hand-edit files in `themes/` because the build overwrites them.
