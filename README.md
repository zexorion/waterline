# Waterline

A minimal monochrome dark theme for [T3 Code](https://t3.codes) built around `#121212` and `#e3e2e2`, turning the chat composer into a living underwater cross-section with a choppy 3D water crest, separated volumetric golden sunbeams, organic morphing caustics, and silver minnows swimming in natural 3D loops — all in pure CSS & SVG with zero JavaScript or app patches.

![Waterline underwater composer theme for T3 Code](docs/preview.png)

## Variants

| Variant | File | Pick it for |
| --- | --- | --- |
| **Waterline** | `waterline.json` | Calm underwater composer with choppy 3D waves, golden sunbeams, organic morphing caustics, and 4 silver minnows on continuous multi-preset 3D loops |
| **Waterline Shark** | `waterline-shark.json` | Same underwater composer, plus a Great White Shark that cruises across every 2.5 minutes (dorsal fin slicing above the waves with a V-wake) while the minnows scatter right and cautiously return from the left |

Both variants are single-file `.json` themes — no extra background images required.

![Waterline Shark passing under the golden sunbeams](docs/preview-shark.png)

## Highlights

- **Pure monochrome palette:** `#121212` canvas, `#181818` frosted surfaces, `#e3e2e2` foreground, and flat single-color controls.
- **Living underwater composer:** Raised 3D perspective water surface wrapping the rounded top corners, separated volumetric sunbeams that illuminate both the water surface and Snell-refracted sub-surface light shafts, non-geometric morphing organic caustics, and 4 silver minnows with smooth 3D banked turns.
- **Great White Shark easter egg (`Waterline Shark`):** Every 2.5 minutes, the minnows sense the predator and dart off-screen to the right while a countershaded Great White Shark (using a CC0 *Carcharodon carcharias* silhouette from PhyloPic) glides past with its dorsal fin cutting above the waves before the school cautiously swims back in from the left.
- **Auto-hiding send button & vertical project pills:** Same clean minimal workspace ergonomics as [Snowline](https://github.com/zexorion/snowline).
- **Unified monochrome bars (optional panels):**
  - **Usage (Machine load):** Compact horizontal CPU, Memory, and Disk bars with luminance grading.
  - **Context:** Matching 4px monochrome context window bar.
  - **Limits:** Matching 4px monochrome session and weekly quota bars with minimal pace hairlines.

<img src="docs/panels.png" width="320" alt="Unified monochrome CPU, Memory, Disk, Limits, and Context panels in Waterline">

## Quick Install (One-Liner)

No git clone needed — download directly into `~/.t3/userdata/themes/` and select the theme in **Settings → Appearance**.

### macOS / Linux / WSL

**Waterline (calm underwater + all panels):**
```sh
mkdir -p ~/.t3/userdata/themes && curl -fsSL https://raw.githubusercontent.com/zexorion/waterline/main/themes/all/waterline.json -o ~/.t3/userdata/themes/waterline.json
```

**Waterline Shark (with 2.5-min shark pass + all panels):**
```sh
mkdir -p ~/.t3/userdata/themes && curl -fsSL https://raw.githubusercontent.com/zexorion/waterline/main/themes/all/waterline-shark.json -o ~/.t3/userdata/themes/waterline-shark.json
```

### Windows PowerShell

**Waterline (calm underwater + all panels):**
```powershell
New-Item -ItemType Directory -Force "$HOME\.t3\userdata\themes" | Out-Null; Invoke-WebRequest "https://raw.githubusercontent.com/zexorion/waterline/main/themes/all/waterline.json" -OutFile "$HOME\.t3\userdata\themes\waterline.json"
```

**Waterline Shark (with 2.5-min shark pass + all panels):**
```powershell
New-Item -ItemType Directory -Force "$HOME\.t3\userdata\themes" | Out-Null; Invoke-WebRequest "https://raw.githubusercontent.com/zexorion/waterline/main/themes/all/waterline-shark.json" -OutFile "$HOME\.t3\userdata\themes\waterline-shark.json"
```

### Pick Specific Panels

Replace `all` in the URL (or copy from `themes/<folder>/`) with any combination:

| Panels included | Folder |
| --- | --- |
| Usage, Context, and Limits | `all` |
| Usage and Context | `usage-context` |
| Usage and Limits | `usage-limits` |
| Context and Limits | `context-limits` |
| Usage only | `usage` |
| Context only | `context` |
| Limits only | `limits` |
| Theme only (keep T3 default panels) | `none` |

### Install With an Agent

Give your AI agent this repository URL and say **"install Waterline"**. It follows [AGENTS.md](AGENTS.md), asks which variant and panels you want, and copies the file for you.

## Showing Optional Panels in T3 Code

T3 Code hides these blocks by default:
1. Open any thread and right-click the **thread details card** on the right.
2. Enable **Machine load** (Usage), **Context window** (Context), or **Usage limits** (Limits).
3. Drag blocks inside the card to reorder them anytime.

## Editing & Building

| File | Purpose |
| --- | --- |
| `src/theme.json` | Core monochrome colors |
| `src/base.css` | Surfaces, sidebar dividers, auto-hide send button, vertical project pills |
| `tools/gen_waterline.py` | Generates `src/variants/waterline.css` and `src/variants/shark.css` |
| `src/variants/*.json` | Variant metadata (`waterline`, `waterline-shark`) |
| `src/mods/*.css` | Optional panel mods (`usage`, `context`, `limits`) |

Run `python3 tools/gen_waterline.py && python3 tools/build.py` after any edit to regenerate every file under `themes/`.

## Credits

- Inspired by Evan Coutre's *"The seasons of prompting"* concept.
- Great White Shark (*Carcharodon carcharias*) silhouette derived from a CC0 Public Domain vector on [PhyloPic](https://www.phylopic.org/).
