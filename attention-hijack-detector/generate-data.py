import json
import random
from datetime import datetime, timedelta

POSTS = [
    # Rage-bait alto
    "Are you STILL supporting these criminals? Wake up, this country is DYING because of them.",
    "BREAKING: What they don't want you to know about the vaccine. Share before it's deleted.",
    "If you voted for X, you're the reason grandma can't afford medicine. Own it.",
    "I can't BELIEVE people are defending this. Absolutely disgusting behavior.",
    "They laughed when I said this would happen. Now look. Told. You. So.",
    "This is what happens when we let THEM run things. Chaos.",
    "Retweet if you're TIRED of being lied to by mainstream media.",
    "You won't believe what this politician just said. It will make you SICK.",
    "The elites are laughing at you while you argue about pronouns.",
    "Every single one of them should be in jail. No exceptions.",
    # Rage-bait medio
    "New policy just dropped and honestly it's a mess. Thoughts?",
    "Kind of frustrating how this keeps happening year after year.",
    "Not sure why we keep electing the same people expecting change.",
    "This decision feels tone-deaf to what most people actually want.",
    "Am I the only one who thinks this is getting out of hand?",
    "Reading the news today made me want to close my laptop.",
    "Feels like nobody in charge actually understands the problem.",
    "Wish more journalists asked the hard questions instead of these softballs.",
    "Prices went up again. When does this end?",
    "Weird timing on this announcement, don't you think?",
    # Neutral / informativo
    "New study published today on urban air quality trends since 2015.",
    "The city council will vote on the transit proposal next Tuesday.",
    "Registration for the community workshop closes Friday at 5pm.",
    "Interesting data on remote work adoption in the Q3 report.",
    "Applications for the scholarship program are now open until March.",
    "Local library announced extended hours starting next month.",
    "Weather forecast shows rain through the weekend, plan accordingly.",
    "New public dataset released on urban tree coverage across regions.",
    "Reminder: daylight saving time changes this Sunday.",
    "Recap of yesterday's panel discussion is now available online.",
    # Rage-bait alto (más variedad)
    "STOP scrolling and read this. Your silence is complicity.",
    "I'm DONE being polite about this. Enough is enough.",
    "They want you distracted. Don't fall for it. STAY ANGRY.",
    "Anyone still defending them at this point is beyond help.",
    "This is why nobody trusts institutions anymore. RIGGED.",
    # Rage-bait medio
    "Honestly starting to lose faith in how things are handled.",
    "Not the worst take I've seen this week, but close.",
    "Something feels off about how this got approved so fast.",
    "I don't have kids and even I think this is a bad idea.",
    "Hard to take this seriously when the track record is what it is.",
    # Neutral
    "Q4 earnings reports start rolling out next week.",
    "Documentation for the new API version is now live.",
    "Reminder about the vaccination clinic on Saturday morning.",
    "Interesting thread on housing supply from an urban economist.",
    "New episode of the science podcast dropped this morning.",
    # Mezcla ambigua
    "Kind of tired of the same debate every four years honestly.",
    "Not saying it's a conspiracy but the timing is suspicious.",
    "Why does nobody talk about this? Genuine question.",
    "At what point do we admit the current approach isn't working?",
    "Feels like we're going in circles as a society.",
]

posts_data = []
for i, text in enumerate(POSTS):
    posts_data.append({
        "id": f"post_{i:03d}",
        "text": text,
        "author": f"user_{random.randint(100, 999)}",
        "platform": random.choice(["twitter", "reddit", "threads"]),
    })

with open("data/posts.json", "w", encoding="utf-8") as f:
    json.dump(posts_data, f, indent=2, ensure_ascii=False)


# Comportamiento simulado: 30 sesiones de scroll en últimos 14 días
sessions = []
base_date = datetime.now() - timedelta(days=14)

for i in range(30):
    session_date = base_date + timedelta(
        days=random.randint(0, 13),
        hours=random.choice([7, 8, 12, 13, 19, 20, 21, 22, 23]),
        minutes=random.randint(0, 59)
    )
    duration_min = random.choice([3, 5, 8, 12, 15, 22, 35, 45])
    posts_viewed = random.sample([p["id"] for p in posts_data], k=random.randint(5, 15))

    sessions.append({
        "session_id": f"sess_{i:03d}",
        "timestamp": session_date.isoformat(),
        "hour": session_date.hour,
        "weekday": session_date.strftime("%A"),
        "duration_minutes": duration_min,
        "posts_viewed": posts_viewed,
    })

with open("data/sessions.json", "w", encoding="utf-8") as f:
    json.dump(sessions, f, indent=2, ensure_ascii=False)

print(f"✅ Generados {len(posts_data)} posts en data/posts.json")
print(f"✅ Generadas {len(sessions)} sesiones en data/sessions.json")