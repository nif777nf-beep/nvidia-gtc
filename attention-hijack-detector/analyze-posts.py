import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"

SYSTEM_PROMPT = """You are an expert in media psychology and rhetoric analysis.
Analyze the given social media post and return ONLY a valid JSON object with this exact schema:
{
  "rage_bait_score": <integer 0-10, where 10 = maximum emotional manipulation>,
  "dominant_emotion": "<one of: anger, fear, outrage, disgust, neutral, hope>",
  "technique": "<one of: outrage_farming, false_dilemma, cherry_picking, in_group_out_group, moral_panic, none>",
  "reasoning": "<one short sentence, max 20 words, explaining WHY>"
}
No markdown, no code fences, no extra text. Just the JSON object."""


def analyze_post(text: str) -> tuple[dict, float]:
    t0 = time.perf_counter()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Post: {text}"}
        ],
        temperature=0.1,
        max_tokens=800
    )
    latency = time.perf_counter() - t0
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").replace("json\n", "", 1)
    return json.loads(raw), latency


with open("data/posts.json", "r", encoding="utf-8") as f:
    posts = json.load(f)

results = []
latencies = []
t_start = time.perf_counter()

for i, post in enumerate(posts):
    print(f"[{i+1}/{len(posts)}] {post['id']}...", end=" ")
    try:
        analysis, lat = analyze_post(post["text"])
        results.append({**post, "analysis": analysis, "latency_seconds": round(lat, 3)})
        latencies.append(lat)
        print(f"score={analysis['rage_bait_score']} ({lat:.2f}s)")
    except Exception as e:
        print(f"❌ {type(e).__name__}: {str(e)[:80]}")
        results.append({**post, "analysis": None, "error": str(e)})
    time.sleep(0.8)

total_wall = time.perf_counter() - t_start

metrics = {
    "model": MODEL,
    "backend": "NVIDIA NIM API (build.nvidia.com) — GPU-accelerated",
    "total_posts": len(posts),
    "successful": len(latencies),
    "total_wall_time_seconds": round(total_wall, 2),
    "avg_latency_per_post_seconds": round(sum(latencies) / len(latencies), 3) if latencies else None,
    "min_latency_seconds": round(min(latencies), 3) if latencies else None,
    "max_latency_seconds": round(max(latencies), 3) if latencies else None,
    "throughput_posts_per_minute": round(len(latencies) / (total_wall / 60), 2),
}

with open("data/posts_analyzed.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

with open("data/nemotron_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print(f"\n✅ {len(latencies)}/{len(posts)} analyzed")
print(f"⏱  Total: {total_wall:.1f}s | Avg: {metrics['avg_latency_per_post_seconds']}s/post | Throughput: {metrics['throughput_posts_per_minute']} posts/min")