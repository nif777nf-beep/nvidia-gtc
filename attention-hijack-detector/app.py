import os
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY"),
)
MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"

# ---------- Data ----------
with open("data/posts_analyzed.json") as f:
    posts = json.load(f)
with open("data/sessions.json") as f:
    sessions = json.load(f)
with open("data/nemotron_metrics.json") as f:
    api_metrics = json.load(f)
with open("data/benchmark_cpu_local.json") as f:
    cpu_bench = json.load(f)
with open("data/benchmark_gpu_l4.json") as f:
    gpu_bench = json.load(f)

posts_ok = [p for p in posts if p.get("analysis")]
posts_by_id = {p["id"]: p for p in posts_ok}

avg_score = sum(p["analysis"]["rage_bait_score"] for p in posts_ok) / len(posts_ok)
speedup = gpu_bench["throughput_posts_per_second"] / cpu_bench["throughput_posts_per_second"]
high_ragebait = sum(1 for p in posts_ok if p["analysis"]["rage_bait_score"] >= 7)
high_pct = round(100 * high_ragebait / len(posts_ok))

NVIDIA_GREEN = "#76B900"
DARK = "#1a1a1a"

PLOTLY_TEMPLATE = dict(
    layout=dict(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color="#e0e0e0"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=20, t=60, b=40),
    )
)

# ---------- Charts ----------
def heatmap_fig():
    rows = []
    for s in sessions:
        scores = [posts_by_id[pid]["analysis"]["rage_bait_score"]
                  for pid in s["posts_viewed"] if pid in posts_by_id]
        if not scores:
            continue
        rows.append({"weekday": s["weekday"], "hour": s["hour"],
                     "avg": sum(scores) / len(scores)})
    df = pd.DataFrame(rows)
    pivot = df.pivot_table(index="weekday", columns="hour", values="avg", aggfunc="mean")
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex([d for d in order if d in pivot.index])

    # Rango completo de horas para que las celdas vacías se muestren consistentes
    all_hours = list(range(pivot.columns.min(), pivot.columns.max() + 1))
    pivot = pivot.reindex(columns=all_hours)

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale=[[0, "#1a3a1a"], [0.5, "#8B7500"], [1, "#B22222"]],
        zmin=0, zmax=10,
        xgap=2, ygap=2,               # separación limpia entre celdas
        hovertemplate="<b>%{y}</b><br>Hour: %{x}:00<br>Rage-bait: %{z:.1f}/10<extra></extra>",
        colorbar=dict(title="Rage-bait", thickness=15, len=0.8),
    ))
    fig.update_layout(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color="#e0e0e0"),
        paper_bgcolor="#1e1e1e",       # fondo sólido dentro del plot
        plot_bgcolor="#1e1e1e",
        margin=dict(l=60, r=20, t=60, b=50),
        title="Attention Hijack Heatmap — When your feed gets loudest",
        height=440,
        xaxis=dict(showgrid=False, tickmode="linear", dtick=2, title="Hour of day"),
        yaxis=dict(showgrid=False, title="Weekday", autorange="reversed"),
    )
    return fig


def emotion_donut():
    from collections import Counter
    emotions = Counter(p["analysis"]["dominant_emotion"] for p in posts_ok)
    color_map = {
        "anger": "#B22222", "outrage": "#D97706", "fear": "#8B5CF6",
        "disgust": "#7C2D12", "neutral": "#6B7280", "hope": "#059669",
    }
    labels = list(emotions.keys())
    colors = [color_map.get(l, "#888") for l in labels]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=list(emotions.values()),
        hole=0.62,
        marker=dict(colors=colors, line=dict(color="#1e1e1e", width=3)),
        textinfo="label+percent",
        textfont=dict(size=13, color="#fff"),
        hovertemplate="<b>%{label}</b><br>%{value} posts (%{percent})<extra></extra>",
    ))
    fig.update_layout(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color="#e0e0e0"),
        paper_bgcolor="#1e1e1e", plot_bgcolor="#1e1e1e",
        margin=dict(l=20, r=20, t=60, b=20),
        title="Emotional footprint of your feed",
        height=400, showlegend=False,
    )
    return fig


def technique_bar():
    from collections import Counter
    techs = Counter(p["analysis"]["technique"] for p in posts_ok
                    if p["analysis"]["technique"] != "none")
    df = pd.DataFrame(techs.most_common(), columns=["Technique", "Count"])
    df["Technique"] = df["Technique"].str.replace("_", " ").str.title()

    fig = go.Figure(go.Bar(
        x=df["Count"], y=df["Technique"], orientation="h",
        marker=dict(
            color=df["Count"],
            colorscale=[[0, "#4B0000"], [0.5, "#B22222"], [1, "#FF6B6B"]],
            line=dict(color="#1e1e1e", width=1),
        ),
        text=df["Count"], textposition="outside",
        textfont=dict(color="#e0e0e0", size=13),
        hovertemplate="<b>%{y}</b><br>%{x} posts<extra></extra>",
    ))
    fig.update_layout(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color="#e0e0e0"),
        paper_bgcolor="#1e1e1e", plot_bgcolor="#1e1e1e",
        margin=dict(l=20, r=40, t=60, b=40),
        title="Manipulation techniques detected by Nemotron",
        height=400, showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, title=""),
        yaxis=dict(showgrid=False, autorange="reversed"),
    )
    return fig


def bench_fig():
    fig = go.Figure(go.Bar(
        x=["CPU (local laptop)", "GPU (NVIDIA L4 · Vertex AI)"],
        y=[cpu_bench["throughput_posts_per_second"],
           gpu_bench["throughput_posts_per_second"]],
        text=[f"{cpu_bench['throughput_posts_per_second']:.0f} posts/s",
              f"{gpu_bench['throughput_posts_per_second']:.0f} posts/s"],
        textposition="outside", textfont=dict(size=15, color="#e0e0e0"),
        marker=dict(
            color=["#555", NVIDIA_GREEN],
            line=dict(color="#1e1e1e", width=1),
        ),
        hovertemplate="<b>%{x}</b><br>%{y:.1f} posts/s<extra></extra>",
        width=[0.5, 0.5],
    ))
    fig.update_layout(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color="#e0e0e0"),
        paper_bgcolor="#1e1e1e", plot_bgcolor="#1e1e1e",
        margin=dict(l=60, r=20, t=60, b=60),
        title=f"Embedding throughput: NVIDIA L4 is {speedup:.1f}× faster",
        yaxis=dict(title="Posts per second", showgrid=True,
                   gridcolor="#2a2a2a", zeroline=False),
        xaxis=dict(showgrid=False),
        height=400, showlegend=False,
    )
    return fig





# ---------- Top posts table ----------
def top_posts_html():
    ranked = sorted(posts_ok, key=lambda p: p["analysis"]["rage_bait_score"], reverse=True)[:5]
    cards = []
    for p in ranked:
        a = p["analysis"]
        color = "#B22222" if a["rage_bait_score"] >= 8 else "#D97706"
        cards.append(f"""
        <div style="background:#2a2a2a;border-left:4px solid {color};
                    padding:16px;margin-bottom:12px;border-radius:6px;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="background:{color};color:white;padding:4px 10px;
                         border-radius:12px;font-weight:600;font-size:13px;">
              {a['rage_bait_score']}/10 · {a['dominant_emotion'].upper()}
            </span>
            <span style="color:#888;font-size:12px;">
              Technique: <b>{a['technique'].replace('_',' ')}</b>
            </span>
          </div>
          <p style="color:#e0e0e0;margin:12px 0 8px 0;font-size:14px;">
            "{p['text']}"
          </p>
          <p style="color:#aaa;font-size:12px;font-style:italic;margin:0;">
            🧠 Nemotron says: {a['reasoning']}
          </p>
        </div>
        """)
    return "\n".join(cards)


# ---------- Live analysis ----------
SYSTEM_PROMPT = """You are an expert in media psychology and rhetoric analysis.
Analyze the given social media post and return ONLY a valid JSON object:
{
  "rage_bait_score": <integer 0-10>,
  "dominant_emotion": "<anger|fear|outrage|disgust|neutral|hope>",
  "technique": "<outrage_farming|false_dilemma|cherry_picking|in_group_out_group|moral_panic|none>",
  "reasoning": "<one short sentence, max 20 words>"
}
No markdown, no code fences, no extra text."""


def analyze_live(text):
    if not text or not text.strip():
        return "### 👆 Paste a post above and click Analyze."
    try:
        r = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": f"Post: {text}"}],
            temperature=0.1, max_tokens=800,
        )
        raw = r.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.strip("`").replace("json\n", "", 1)
        a = json.loads(raw)
        color = "#B22222" if a["rage_bait_score"] >= 7 else ("#D97706" if a["rage_bait_score"] >= 4 else "#059669")
        return f"""
<div style="background:#2a2a2a;border-radius:8px;padding:20px;border-top:4px solid {color};">
  <div style="display:flex;gap:20px;align-items:center;margin-bottom:16px;">
    <div style="font-size:48px;font-weight:800;color:{color};">{a['rage_bait_score']}<span style="font-size:20px;color:#888;">/10</span></div>
    <div>
      <div style="color:#888;font-size:12px;text-transform:uppercase;letter-spacing:1px;">Rage-bait score</div>
      <div style="color:#e0e0e0;font-size:18px;font-weight:600;margin-top:4px;">{a['dominant_emotion'].title()} · {a['technique'].replace('_',' ').title()}</div>
    </div>
  </div>
  <div style="background:#1a1a1a;padding:14px;border-radius:6px;">
    <div style="color:#76B900;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">🧠 Nemotron reasoning</div>
    <div style="color:#e0e0e0;font-size:14px;">{a['reasoning']}</div>
  </div>
  <div style="color:#666;font-size:11px;margin-top:12px;text-align:right;">Powered by NVIDIA Nemotron via NIM API</div>
</div>
"""
    except Exception as e:
        return f"❌ Error: {e}"


EXAMPLE_POSTS = [
    "STOP scrolling. If you're not outraged by this, you're part of the problem.",
    "New study shows moderate improvement in air quality across urban centers since 2020.",
    "They don't want you to see this. Share before it gets deleted forever.",
]


# ---------- UI ----------
CUSTOM_CSS = """
.gradio-container { max-width: 1200px !important; font-family: Inter, system-ui, sans-serif; }
.hero {
  background: linear-gradient(135deg, #0f1f0f 0%, #1a1a1a 100%);
  border: 1px solid #2a2a2a; border-radius: 12px;
  padding: 32px; margin-bottom: 20px;
}
.hero h1 { color: #fff; font-size: 34px; margin: 0 0 8px 0; font-weight: 700; }
.hero p  { color: #aaa; font-size: 16px; margin: 0; }
.badges  { margin-top: 14px; }
.badge   {
  display: inline-block; background: #2a2a2a; color: #76B900;
  padding: 4px 12px; border-radius: 12px; font-size: 12px;
  font-weight: 600; margin-right: 8px; border: 1px solid #333;
}
.kpi {
  background: #1e1e1e; border: 1px solid #2a2a2a;
  border-radius: 10px; padding: 20px; text-align: center;
}
.kpi-value { font-size: 32px; font-weight: 800; color: #76B900; margin: 0; }
.kpi-label { font-size: 12px; color: #888; text-transform: uppercase; letter-spacing: 1px; margin-top: 4px; }
.section-title { color: #fff; font-size: 22px; font-weight: 700; margin: 20px 0 8px 0; }
.section-sub   { color: #999; font-size: 14px; margin: 0 0 16px 0; }
.insight {
  background: #1a2a1a; border-left: 3px solid #76B900;
  padding: 12px 16px; border-radius: 4px; margin-top: 12px; color: #ccc; font-size: 14px;
}
"""

with gr.Blocks(title="Attention Hijack Detector", theme=gr.themes.Base(
        primary_hue="green", neutral_hue="slate",
        font=[gr.themes.GoogleFont("Inter"), "system-ui"]), css=CUSTOM_CSS) as demo:

    gr.HTML(f"""
    <div class="hero">
      <h1>🧠 Attention Hijack Detector</h1>
      <p>See when your social feed exploits your emotions — analyzed post-by-post by NVIDIA Nemotron, deployed on Google Cloud.</p>
      <div class="badges">
        <span class="badge">⚡ NVIDIA Nemotron</span>
        <span class="badge">☁ Google Cloud Vertex AI</span>
        <span class="badge">🟢 NVIDIA L4 GPU</span>
        <span class="badge">#NVIDIAGTC</span>
      </div>
    </div>
    """)

    with gr.Row():
        gr.HTML(f'<div class="kpi"><p class="kpi-value">{len(posts_ok)}</p><p class="kpi-label">Posts analyzed</p></div>')
        gr.HTML(f'<div class="kpi"><p class="kpi-value">{avg_score:.1f}/10</p><p class="kpi-label">Avg rage-bait score</p></div>')
        gr.HTML(f'<div class="kpi"><p class="kpi-value">{high_pct}%</p><p class="kpi-label">High-manipulation posts</p></div>')
        gr.HTML(f'<div class="kpi"><p class="kpi-value">{speedup:.1f}×</p><p class="kpi-label">L4 GPU speedup vs CPU</p></div>')

    with gr.Tabs():
        with gr.Tab("🔥 When you get hijacked"):
            gr.HTML('<div class="section-title">Your attention, mapped</div>'
                    '<div class="section-sub">Simulated scroll sessions across 14 days. Redder cells = periods when your feed served heavier emotional bait.</div>')
            gr.Plot(heatmap_fig())
            gr.HTML('<div class="insight">💡 <b>What this means:</b> late-night and lunch-hour scrolls tend to expose you to the most emotionally charged content. Not a coincidence — it\'s when engagement algorithms optimize hardest.</div>')

        with gr.Tab("🎭 Emotional footprint"):
            gr.HTML('<div class="section-title">What your feed makes you feel</div>'
                    '<div class="section-sub">Nemotron classified the dominant emotion of every post and the manipulation technique used.</div>')
            with gr.Row():
                gr.Plot(emotion_donut())
                gr.Plot(technique_bar())
            gr.HTML('<div class="insight">💡 <b>What this means:</b> anger and outrage aren\'t accidents — they are the two emotions with the highest sharing rates. Platforms know this.</div>')

        with gr.Tab("😡 Top offenders"):
            gr.HTML('<div class="section-title">The 5 most manipulative posts in your sample</div>'
                    '<div class="section-sub">Ranked by rage-bait score. Each card includes the technique and Nemotron\'s reasoning.</div>')
            gr.HTML(top_posts_html())

        with gr.Tab("🔍 Analyze any post"):
            gr.HTML('<div class="section-title">Try it yourself</div>'
                    '<div class="section-sub">Paste any social post — Nemotron will score it and explain why.</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    inp = gr.Textbox(label="Post text", lines=5,
                                     placeholder="Paste a tweet, Reddit comment, LinkedIn post…")
                    gr.Examples(EXAMPLE_POSTS, inputs=inp, label="Or try one of these:")
                    btn = gr.Button("🧠 Analyze with Nemotron", variant="primary", size="lg")
                with gr.Column(scale=3):
                    out = gr.HTML()
            btn.click(analyze_live, inp, out)

        with gr.Tab("⚡ GPU vs CPU"):
            gr.HTML('<div class="section-title">Why NVIDIA GPUs on Google Cloud matter</div>'
                    '<div class="section-sub">Same embedding workload, two hardware setups. All-MiniLM-L6-v2 encoding 50 posts, 3 runs averaged.</div>')
            gr.Plot(bench_fig())
            gr.HTML(f'''
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px;">
              <div class="kpi"><p class="kpi-value">{cpu_bench["model_load_seconds"]:.1f}s → {gpu_bench["model_load_seconds"]:.1f}s</p><p class="kpi-label">Model load time (CPU → L4)</p></div>
              <div class="kpi"><p class="kpi-value">{cpu_bench["model_load_seconds"]/gpu_bench["model_load_seconds"]:.1f}×</p><p class="kpi-label">Faster cold start on Vertex AI</p></div>
            </div>
            <div class="insight">💡 <b>What this means:</b> even on a small model, the L4 is {speedup:.1f}× faster per batch and cold-starts {cpu_bench["model_load_seconds"]/gpu_bench["model_load_seconds"]:.1f}× quicker. On larger models (BGE-large, E5-Mistral), CPU becomes prohibitive; GPU is the only way to make retrieval real-time.</div>
            <div class="insight">📊 <b>Nemotron API run:</b> {api_metrics["successful"]}/{api_metrics["total_posts"]} posts analyzed in {api_metrics["total_wall_time_seconds"]}s — {api_metrics["throughput_posts_per_minute"]} posts/min, avg {api_metrics["avg_latency_per_post_seconds"]}s/post. Reasoning model produces explainable JSON, not just a class label.</div>
            ''')

        with gr.Tab("🏗 How it works"):
            gr.HTML('''
            <div class="section-title">Architecture</div>
            <div class="section-sub">Built to be honest about the trade-offs and cheap to reproduce.</div>
            <div style="background:#1e1e1e;border:1px solid #2a2a2a;border-radius:10px;padding:24px;font-family:monospace;color:#ccc;line-height:1.8;">
              <b style="color:#76B900;">1. Data</b><br>
              50 synthetic social posts (varied rage-bait levels) + 30 simulated scroll sessions.<br><br>
              <b style="color:#76B900;">2. Analysis</b><br>
              Each post → NVIDIA Nemotron (nemotron-3-nano-omni-30b-a3b-reasoning) via NIM API.<br>
              Returns: rage-bait score, dominant emotion, manipulation technique, one-line reasoning.<br><br>
              <b style="color:#76B900;">3. Behavior modeling</b><br>
              Sessions × posts → attention heatmap across weekday × hour.<br><br>
              <b style="color:#76B900;">4. Benchmark</b><br>
              MiniLM embeddings on CPU (local) vs NVIDIA L4 (Vertex AI Workbench).<br>
              Real numbers, no marketing.<br><br>
              <b style="color:#76B900;">5. Deploy</b><br>
              Gradio app → containerized → Google Cloud Run (serverless).<br>
            </div>
            <div class="insight">🔗 Full code, dataset, and reproduction guide on GitHub. Everything runs on free tiers.</div>
            ''')

    gr.HTML('''
    <div style="text-align:center;color:#666;font-size:12px;margin-top:30px;padding:20px;border-top:1px solid #2a2a2a;">
      Built for the NVIDIA × Google Cloud GTC Berlin Golden Ticket · #NVIDIAGTC<br>
      Nemotron reasoning + L4 GPU on Vertex AI + Cloud Run
    </div>
    ''')

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)