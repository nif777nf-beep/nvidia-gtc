# 🧠 Attention Hijack Detector

> **See when your social feed exploits your emotions — analyzed post-by-post by NVIDIA Nemotron, deployed on Google Cloud.**

[![NVIDIA Nemotron](https://img.shields.io/badge/NVIDIA-Nemotron_3_Nano_Omni-76B900?style=flat&logo=nvidia&logoColor=white)](https://build.nvidia.com/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning)
[![Google Cloud](https://img.shields.io/badge/Google_Cloud-Run_%2B_Vertex_AI-4285F4?style=flat&logo=googlecloud&logoColor=white)](https://cloud.google.com/run)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GTC Berlin](https://img.shields.io/badge/%23NVIDIAGTC-Berlin_Golden_Ticket-76B900?style=flat)](https://www.nvidia.com/gtc/)

**🌐 Live demo:** https://attention-hijack-861790565574.us-central1.run.app

![Dashboard preview](docs/screenshots/dashboard-hero.png)

---

## The Problem

Social feeds are optimized for one thing: keeping you scrolling. Outrage, fear, and moral panic are the emotions that drive the most engagement — so algorithms surface them, and creators learn to produce them. Most people don't realize how much of their feed is designed to hijack their attention through emotional manipulation, not through the content they consciously chose to follow.

**This project makes the hijack visible.**

---

## What It Does

- 🔥 **Attention Hijack Heatmap** — maps when your scroll sessions expose you to the most emotionally manipulative content, across weekday × hour.
- 🎭 **Emotional footprint** — classifies the dominant emotion and rhetorical technique of every post in your feed.
- 🔍 **Live post analyzer** — paste any tweet, Reddit comment, or LinkedIn post. Nemotron returns a 0-10 rage-bait score, the manipulation technique detected, and a one-line explanation.
- ⚡ **Real GPU vs CPU benchmark** — same embedding workload on a consumer laptop CPU vs an NVIDIA L4 running on Vertex AI Workbench. No marketing numbers, real measurements.

### Attention Hijack Heatmap
![Heatmap](docs/screenshots/heatmap.png)

### Live Post Analyzer
![Live analyzer](docs/screenshots/live-analyzer.png)

### GPU vs CPU Benchmark
![GPU vs CPU](docs/screenshots/gpu-vs-cpu.png)

---

## Where This Scales Next 🚀

The same reasoning + speed loop unlocks entirely different problems:

- 📈 **Marketing at seasonal peaks** — Black Friday, Christmas, back-to-school. When millions of users react in real time, whoever processes sentiment first ships the winning ad. Speed is the moat.
- 🗳 **Political campaigns** — measure how emotional manipulation moves across regions and time windows in real time, not weeks later in a post-mortem PDF.
- 🧠 **Behavioral neuroscience** — model an entire virtual population as a graph: users as nodes, posts as edges weighted by emotional exposure. Study how outrage propagates, which nodes are super-spreaders of manipulation, and where a small intervention breaks the cascade.

The bottleneck was never "can we analyze content." It was "can we analyze it fast enough for the analysis to still matter." NVIDIA Nemotron + Google Cloud GPU infrastructure shrinks that latency window from days to seconds.

---

## Architecture

```mermaid
flowchart LR
    A[Synthetic posts<br/>+ scroll sessions] --> B[NVIDIA Nemotron<br/>via NIM API]
    B --> C[Post analyses<br/>JSON]
    C --> D[Gradio Dashboard]
    E[NVIDIA L4 GPU<br/>Vertex AI Workbench] -->|Embedding benchmark| D
    D -->|Deployed on| F[Google Cloud Run]
    G[Google Secret Manager] -->|NVIDIA_API_KEY| F
```

**Why this shape:**
- **Nemotron via NIM API** for reasoning-heavy classification — no GPU quota bottleneck, immediate access to a 30B reasoning model.
- **L4 on Vertex AI** for the benchmark — proves the value of NVIDIA GPU acceleration on GCP with real numbers.
- **Cloud Run** for the app — serverless, scales to zero, free tier friendly.
- **Secret Manager** so the API key is never in the container or the repo.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Reasoning model** | NVIDIA Nemotron-3 Nano Omni 30B (via NIM API) |
| **GPU compute** | NVIDIA L4 on Google Cloud Vertex AI Workbench |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` |
| **App framework** | Gradio 4 |
| **Visualization** | Plotly |
| **Runtime** | Google Cloud Run (serverless container) |
| **Container registry** | Google Artifact Registry |
| **Secrets** | Google Secret Manager |
| **Build** | Google Cloud Build |
| **Language** | Python 3.12 |

---

## Reproduce It Locally

**Requirements:** Python 3.12+, a free NVIDIA API key from [build.nvidia.com](https://build.nvidia.com).

```bash
# 1. Clone
git clone https://github.com/zai-zu/nvidia-gtc.git
cd nvidia-gtc/attention-hijack-detector

# 2. Virtual env
python -m venv venv
.\venv\Scripts\Activate.ps1      # Windows PowerShell
# source venv/bin/activate       # Linux / macOS

# 3. Install
pip install -r requirements.txt

# 4. Add your NVIDIA API key
echo "NVIDIA_API_KEY=nvapi-your-key-here" > .env

# 5. (Optional) Regenerate data
python generate-data.py
python analyze-posts.py

# 6. Run the dashboard
python app.py
```

Open http://127.0.0.1:7860.

---

## Reproduce the GPU Benchmark

The benchmark runs the same embedding script on two machines and compares them.

**On your laptop (CPU):**
```bash
python benchmark-embeddings.py
# Produces data/benchmark_cpu_local.json
```

**On Vertex AI Workbench with NVIDIA L4:**
1. Create a Workbench instance with `g2-standard-4` machine type (1 × L4, 4 vCPU, 16 GB RAM).
2. Open JupyterLab → Terminal.
3. Upload `benchmark-embeddings.py` and `data/posts.json`.
4. Install and run:
```bash
   pip install --upgrade scikit-learn numpy
   pip install sentence-transformers
   python benchmark-embeddings.py
   # Produces data/benchmark_gpu_l4.json
```

![NVIDIA-SMI on Vertex AI](docs/screenshots/nvidia-smi.png)

---

## Benchmark Results

| Metric | CPU (consumer laptop) | GPU (NVIDIA L4 on Vertex AI) | Speedup |
|---|---|---|---|
| Model load time | ~62 s | ~4.5 s | **~13×** |
| Avg encode (50 posts) | 0.043 s | 0.018 s | **~2.4×** |
| Throughput | ~1,156 posts/s | ~2,835 posts/s | **~2.4×** |

**Honest note:** MiniLM is tiny — 22M params. The 2.4× gap looks modest because CPU can already handle small models. The point of the benchmark is directional: the gap widens dramatically with production-scale embedding models (BGE-large, E5-Mistral) where GPU becomes the only viable option for real-time retrieval.

**Nemotron reasoning run** on the same 50 posts:

| Metric | Value |
|---|---|
| Successful analyses | 46 / 50 |
| Wall time | 448.7 s |
| Avg latency per post | 8.26 s |
| Throughput | 6.15 posts/min |

Latency reflects that this is a **reasoning model** — it produces explainable JSON (score + emotion + technique + reasoning), not just a class label.

---

## Deploy to Google Cloud Run

Prerequisites: a GCP project with billing enabled, `gcloud` CLI authenticated.

```bash
export PROJECT_ID=your-project-id
export REGION=us-central1

# Enable APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
  cloudbuild.googleapis.com secretmanager.googleapis.com

# Store the NVIDIA API key as a secret
echo -n "nvapi-your-key" | gcloud secrets create nvidia-api-key --data-file=-

# Create Artifact Registry repo
gcloud artifacts repositories create nvidia-gtc-repo \
  --repository-format=docker --location=$REGION

# Build the container
gcloud builds submit \
  --tag $REGION-docker.pkg.dev/$PROJECT_ID/nvidia-gtc-repo/attention-hijack:v1

# Deploy to Cloud Run with the secret injected
gcloud run deploy attention-hijack \
  --image $REGION-docker.pkg.dev/$PROJECT_ID/nvidia-gtc-repo/attention-hijack:v1 \
  --region $REGION \
  --allow-unauthenticated \
  --port 8080 \
  --memory 2Gi \
  --set-secrets NVIDIA_API_KEY=nvidia-api-key:latest
```

Cloud Run returns a public URL. Open it — the dashboard is live.

---

## Design Decisions

**Why the NIM API instead of self-hosted Nemotron?**
GPU quota on a free-tier GCP project is limited to 1 GPU globally. Self-hosting the 30B Nemotron on an L4 while also serving the app would need at least two GPUs or complex model swapping. The NIM API removes that bottleneck and lets the project run end-to-end on free credits.

**Why a reasoning model instead of a classifier?**
The judge criterion is "impact for developers or users." A reasoning model returns *why* a post is manipulative, not just *that* it is — which is what makes the output actionable and educational instead of another opaque black-box score.

**Why MiniLM for the CPU vs GPU benchmark?**
A small model runs fast in both places, so the comparison isolates the hardware difference cleanly. Using a large model would make CPU crash or take minutes — an easier headline but a less rigorous comparison.

**Why synthetic data?**
Time-boxed to a few hours. Synthetic posts + simulated scroll sessions let the pipeline be fully reproducible without violating any platform's ToS. The pipeline is drop-in ready for a real Twitter/X data export.

---

## Roadmap

- 🔒 **Self-host Nemotron on L4** for real-time low-latency inference (needs quota increase).
- 📥 **Real X/Twitter data import** via the official archive export.
- 🧩 **Chrome extension** that blurs high rage-bait posts in-feed based on a per-user vulnerability profile.
- 🕸 **Graph-based propagation model** — behavioral neuroscience use case.
- 🌍 **Multilingual support** — currently English only.

---

## Credits

Built by **[zai-zu](https://github.com/zai-zu)** for the **NVIDIA × Google Cloud GTC Berlin Golden Ticket** hackathon.

Powered by:
- [NVIDIA Nemotron](https://build.nvidia.com) — reasoning inference
- [Google Cloud](https://cloud.google.com) — Vertex AI, Cloud Run, Artifact Registry, Secret Manager
- [Gradio](https://gradio.app), [Plotly](https://plotly.com), [sentence-transformers](https://www.sbert.net)

---

## License

MIT — see [LICENSE](LICENSE).