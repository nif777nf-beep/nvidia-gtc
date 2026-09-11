import json
import time
import platform
import torch
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Detect hardware
if torch.cuda.is_available():
    device = "cuda"
    hw_name = torch.cuda.get_device_name(0)
    hw_type = "GPU"
else:
    device = "cpu"
    hw_name = platform.processor() or platform.machine()
    hw_type = "CPU"

print(f"🖥  Hardware: {hw_type} — {hw_name}")
print(f"📦 Model: {MODEL_NAME}")
print(f"⚙  Device: {device}\n")

# Load posts
with open("data/posts.json", "r", encoding="utf-8") as f:
    posts = json.load(f)
texts = [p["text"] for p in posts]

# Load model
print("Loading model...")
t0 = time.perf_counter()
model = SentenceTransformer(MODEL_NAME, device=device)
load_time = time.perf_counter() - t0
print(f"✅ Model loaded in {load_time:.2f}s\n")

# Warmup 
_ = model.encode(texts[:2], show_progress_bar=False)

# Benchmark
runs = []
for i in range(3):
    t0 = time.perf_counter()
    embeddings = model.encode(texts, show_progress_bar=False, batch_size=32)
    elapsed = time.perf_counter() - t0
    runs.append(elapsed)
    print(f"Run {i+1}: {elapsed:.3f}s ({len(texts)/elapsed:.1f} posts/s)")

avg = sum(runs) / len(runs)
result = {
    "hardware_type": hw_type,
    "hardware_name": hw_name,
    "device": device,
    "model": MODEL_NAME,
    "num_posts": len(texts),
    "embedding_dim": int(embeddings.shape[1]),
    "model_load_seconds": round(load_time, 3),
    "runs_seconds": [round(r, 3) for r in runs],
    "avg_seconds": round(avg, 3),
    "throughput_posts_per_second": round(len(texts) / avg, 2),
}

# Save file
suffix = "gpu_l4" if device == "cuda" else "cpu_local"
out_path = f"data/benchmark_{suffix}.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"\n✅ Saved to {out_path}")
print(f"📊 Avg: {avg:.3f}s | Throughput: {result['throughput_posts_per_second']} posts/s")