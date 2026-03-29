# 🎬 SOPVid - AI-Powered SOP to Training Video Generator

> Transform any Standard Operating Procedure PDF into a fully narrated, subtitled training video - automatically.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![Azure OpenAI](https://img.shields.io/badge/Azure%20OpenAI-GPT--4o--mini-412991?logo=openai&logoColor=white)](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
[![Azure Speech](https://img.shields.io/badge/Azure%20TTS-Neural%20Voice-0078D4?logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com/en-us/products/ai-services/text-to-speech)
[![MoviePy](https://img.shields.io/badge/Video-MoviePy-red?logo=youtube&logoColor=white)](https://zulko.github.io/moviepy/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ✨ What It Does

SOPVid is a 6-stage AI pipeline that ingests a structured SOP (Standard Operating Procedure) PDF and outputs a polished, narrated training video - complete with subtitles - with zero manual editing.

**Input:** A PDF like `ASN_CREATION_SOP.pdf`
**Output:** `ASN_CREATION_SOP_final_training_video.mp4`

Each step in the SOP becomes a standalone video scene: the relevant screenshot is shown on screen, a friendly AI voice narrates the instruction, and subtitles appear automatically.

---

## 🎥 Demo

<!-- SCREENSHOT: Replace the placeholder below with your actual demo GIF -->
<!-- Capture: Run the pipeline and screen-record it. Convert to GIF using tools like -->
<!-- LICEcap (Windows/Mac), Peek (Linux), or ffmpeg: -->
<!-- ffmpeg -i demo.mp4 -vf "fps=10,scale=960:-1" -loop 0 demo.gif -->

![SOPVid Pipeline Demo](docs/demo/demo_full_pipeline.gif)
> ☝️ *Replace this with your own screen recording GIF - see [Capture Guide](#-capture-guide) below*

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        SOPVid Pipeline                          │
│                                                                 │
│  📄 SOP PDF                                                     │
│      │                                                          │
│      ▼                                                          │
│  [Step 1] Extract Text + Images ──── PyMuPDF ────────────────▶ │
│      │                                   └─▶ images/, .json    │
│      ▼                                                          │
│  [Step 2] Describe Screenshots ───── GPT-4o-mini (Vision) ───▶ │
│      │                                   └─▶ descriptions in JSON│
│      ▼                                                          │
│  [Step 3] Generate Narrations ────── GPT-4o-mini (Text) ─────▶ │
│      │                                   └─▶ narration fields   │
│      ▼                                                          │
│  [Step 4] Synthesize Audio ─────── Azure Neural TTS ─────────▶ │
│      │                                   └─▶ .mp3 per step      │
│      ▼                                                          │
│  [Step 5] Render Video Scenes ───── MoviePy ─────────────────▶ │
│      │                                   └─▶ scene_XX.mp4       │
│      ▼                                                          │
│  [Step 6] Combine Clips ─────────── MoviePy ─────────────────▶ │
│                                         └─▶ 🎬 final_video.mp4  │
└─────────────────────────────────────────────────────────────────┘
```

<!-- ARCHITECTURE DIAGRAM: A visual version of this is embedded below. -->
<!-- You can replace it with an exported PNG from the project's architecture.svg -->

---

## 📂 Project Structure

```
sopvid/
├── step1_extract.py            # Stage 1 - PDF text & image extraction (PyMuPDF)
├── step2_describe.py           # Stage 2 - GPT-4o-mini vision: screenshot descriptions
├── step3_narrate.py            # Stage 3 - GPT-4o-mini: spoken narration generation
├── step4_audio.py              # Stage 4 - Azure Neural TTS: MP3 synthesis
├── step5_video.py              # Stage 5 - MoviePy: scene rendering with subtitles
├── step6_combine.py            # Stage 6 - MoviePy: clip concatenation → final MP4
│
├── run_pipeline.py             # 🚀 One-command full pipeline runner
│
├── sop_inputs/                 # 📥 Drop your SOP PDFs here
├── sop_outputs/                # 📤 All generated artifacts land here
│   └── <SOP_NAME>/
│       ├── images/             # Extracted screenshots
│       ├── audio_narratives/   # Synthesized .mp3 files
│       ├── video_scenes/       # Per-step .mp4 clips
│       ├── <SOP>_structured.json  # Enriched SOP data (central state file)
│       └── <SOP>_final_video.mp4  # 🎬 Final output
│
├── docs/
│   ├── screenshots/            # README screenshots (see Capture Guide)
│   └── demo/                   # Demo GIFs and video clips
│
├── .env.example                # API credentials template
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### Prerequisites

- Python 3.10+
- An [Azure OpenAI](https://azure.microsoft.com/en-us/products/ai-services/openai-service) resource with `gpt-4o-mini` deployed
- An [Azure Speech](https://azure.microsoft.com/en-us/products/ai-services/text-to-speech) resource
- `ffmpeg` installed on your system ([download](https://ffmpeg.org/download.html))
- A font file for subtitles (e.g. `arial/ARIAL.TTF` - update path in `step5_video.py`)

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/sopvid.git
cd sopvid
pip install -r requirements.txt
python -m nltk.downloader punkt
```

### Configure credentials

```bash
cp .env.example .env
# Edit .env and fill in your Azure keys
```

Your `.env` should look like:

```env
AZURE_OPENAI_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_SPEECK_API_KEY=your_speech_key_here
AZURE_SPEECH_REGION=eastus
```

---

## 🚀 Usage

### One-command pipeline

```bash
python run_pipeline.py --sop "sop_inputs/MY_PROCESS_SOP.pdf"
```

The final video will be saved to:
```
sop_outputs/MY_PROCESS_SOP/MY_PROCESS_SOP_final_video.mp4
```

### Run stages individually

```bash
python step1_extract.py        # Extract text + images from SOP PDF
python step2_describe.py       # Add image descriptions via GPT-4o-mini vision
python step3_narrate.py        # Generate narration scripts
python step4_audio.py          # Synthesize MP3 audio (Azure TTS)
python step5_video.py          # Render per-step video scenes
python step6_combine.py        # Combine all scenes into final MP4
```

> Update the file paths inside each script's `__main__` block to match your SOP name.

---

## 🖼️ Screenshots

### Step 1 - PDF Extraction
<!-- SCREENSHOT: Open the SOP PDF in a viewer, run step1, then take a screenshot of -->
<!-- the terminal output and the generated images/ folder in VS Code Explorer -->
![Step 1 - Extraction](docs/screenshots/01_input_sop_pdf.png)

### Step 2 - Structured JSON with Image Descriptions
<!-- SCREENSHOT: Open the _structured.json in VS Code, expand a step object that has -->
<!-- a filled "description" field. Show both the JSON and the corresponding image side by side. -->
![Step 2 - Image Descriptions](docs/screenshots/02_extracted_json.png)

### Step 3 - AI-Generated Narrations
<!-- SCREENSHOT: Same JSON, now scrolled to a step with the "narration" field populated. -->
![Step 3 - Narrations](docs/screenshots/03_narrations_filled.png)

### Step 4 - Audio Files
<!-- SCREENSHOT: The audio_narratives/ folder open in File Explorer, showing MP3 files -->
![Step 4 - Audio](docs/screenshots/04_audio_folder.png)

### Step 5 & 6 - Final Video Output
<!-- SCREENSHOT: The final MP4 open in VLC or Windows Media Player, paused on a frame -->
<!-- showing the subtitle and screenshot side by side -->
![Final Video](docs/screenshots/05_final_video_player.png)

---

## 📸 Capture Guide

To make this README shine in your portfolio, here's exactly what to record:

### Screenshots (PNG, 1280×720 or 1920×1080)

| File | What to capture |
|------|----------------|
| `01_input_sop_pdf.png` | PDF open in a viewer + terminal showing step 1 starting |
| `02_extracted_json.png` | VS Code with `_structured.json` open, showing a step object |
| `03_narrations_filled.png` | Same JSON with `"narration"` field filled |
| `04_audio_folder.png` | File explorer showing generated `.mp3` files |
| `05_final_video_player.png` | Final `.mp4` paused on a subtitle frame in VLC |

**Tip:** Use [ShareX](https://getsharex.com/) (Windows) or `flameshot` (Linux) for clean, annotated screenshots.

### Screen Recording → GIF (for the demo section)

```bash
# Install ffmpeg if needed: https://ffmpeg.org/download.html

# Convert screen recording to a looping GIF (10fps, 960px wide)
ffmpeg -i your_recording.mp4 -vf "fps=10,scale=960:-1:flags=lanczos" -loop 0 docs/demo/demo_full_pipeline.gif
```

**What to record (2–3 minutes):**
1. Terminal: `python run_pipeline.py --sop sop_inputs/SAMPLE.pdf` - let it run through all 6 stages
2. File Explorer: show the output folder filling up with images, MP3s, MP4 clips
3. Video Player: open the final MP4 and play 30 seconds of it

---

## 💡 How It Works - Stage by Stage

**Stage 1 - Extract (`step1_extract.py`)**
Uses PyMuPDF (`fitz`) to extract page text and embedded images from the SOP PDF. An Azure OpenAI call groups extracted lines into logical user-action steps and outputs a structured JSON file.

**Stage 2 - Describe (`step2_describe.py`)**
For every screenshot in the JSON, a GPT-4o-mini vision call generates a detailed, documentation-style description - noting exact UI labels, button positions, callouts, and annotations.

**Stage 3 - Narrate (`step3_narrate.py`)**
Each step's text + image description is sent to GPT-4o-mini to produce a clean, friendly spoken narration - the kind a trainer would say out loud, not a robotic copy of the source text.

**Stage 4 - Audio (`step4_audio.py`)**
Azure Cognitive Services Text-to-Speech synthesizes each narration into an MP3 using the `en-IN-AartiNeural` voice (configurable). Pricing is tracked per step.

**Stage 5 - Video Scenes (`step5_video.py`)**
MoviePy composes each scene: the step's screenshot is displayed at 1280×720, the MP3 audio plays, and sentence-timed subtitles are burnt in at the bottom.

**Stage 6 - Combine (`step6_combine.py`)**
All `scene_XX.mp4` clips are concatenated in order into the final training video.

---

## 🔧 Configuration

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| GPT deployment | `.env` | `gpt-4o-mini` | Azure OpenAI deployment name |
| TTS voice | `step4_audio.py` | `en-IN-AartiNeural` | Azure neural voice |
| Video resolution | `step5_video.py` | `1280×720` | Output scene resolution |
| Font path | `step5_video.py` | `arial/ARIAL.TTF` | Subtitle font (update to your system path) |
| TTS price (INR) | `step4_audio.py` | `₹1275.47/1M chars` | Used only for cost reporting |

---

## ☁️ Deployment & Sharing

SOPVid is a local processing pipeline - the heavy lifting is done by Azure APIs, so there's no server to host. Here are the best ways to share your output:

| Goal | Recommended approach |
|------|---------------------|
| Share the output video | Upload the final MP4 to **Google Drive** or **YouTube (Unlisted)** |
| Wrap it in a web UI | Add a [Gradio](https://gradio.app/) or [Streamlit](https://streamlit.io/) frontend (free hosting on HuggingFace Spaces / Streamlit Cloud) |
| Run in the cloud | Use **GitHub Actions** or an **Azure Function** to trigger the pipeline on PDF upload |

> A Gradio/Streamlit wrapper is a great next step to make this portfolio-ready as a live demo!

---

## 🛣️ Roadmap

- [ ] Streamlit / Gradio web UI for drag-and-drop SOP upload
- [ ] Support for multi-column and tabular SOP layouts
- [ ] Configurable voice & language selection (currently `en-IN-AartiNeural`)
- [ ] Transition animations between video scenes
- [ ] Azure Blob Storage integration for cloud-native output
- [ ] Cost dashboard - real-time token + TTS spend tracking

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you'd like to change.

---

## 📄 License

[MIT](LICENSE) - free to use, modify, and distribute.

---

## 👤 Author

Built by **[Your Name]** - AI/ML engineer passionate about GenAI automation and document intelligence.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin&logoColor=white)](https://linkedin.com/in/YOUR_HANDLE)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?logo=github&logoColor=white)](https://github.com/YOUR_USERNAME)
[![Portfolio](https://img.shields.io/badge/Portfolio-Visit-FF6B6B?logo=google-chrome&logoColor=white)](https://your-portfolio.com)

---

*If you found this useful, please consider giving it a ⭐ - it helps others discover the project!*
