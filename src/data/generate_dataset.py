import random
import pandas as pd
import numpy as np
from pathlib import Path

GENRES = [
    "Technology", "Science", "Business", "Comedy", "True Crime",
    "Health", "Education", "News", "Sports", "Music",
    "Society & Culture", "History", "Arts", "Fiction", "Self-Improvement"
]

PODCAST_TEMPLATES = {
    "Technology": [
        "The Debug Log", "Code & Coffee", "Silicon Minds", "Byte-Sized Tech",
        "The API Hour", "Kernel Panic", "Stack Overflow Stories", "Tech Unplugged"
    ],
    "Science": [
        "Lab Notes", "The Curious Mind", "Quantum Leaps", "Science Friday Live",
        "The Experiment", "Cosmos Talk", "Brain Waves", "Nature Calls"
    ],
    "Business": [
        "The Startup Grind", "Market Pulse", "Founder Stories", "The Growth Show",
        "Money Matters", "Pitch Perfect", "Scale Up", "The Hustle Daily"
    ],
    "Comedy": [
        "Laugh Track", "Comedy Central Live", "Stand Up Sit Down",
        "The Punchline", "Joke Lab", "Funny Business", "Off Script"
    ],
    "True Crime": [
        "Cold Case Files", "The Evidence Room", "Unsolved", "Crime Scene",
        "The Investigation", "Dark Corners", "Case Closed"
    ],
    "Health": [
        "Mindful Living", "The Wellness Hour", "Body & Mind", "Health Hacks",
        "The Doctor's Office", "Nutrition Lab", "Fit Talk"
    ],
    "Education": [
        "Learn Something New", "The Classroom", "Knowledge Drop",
        "Deep Dive Learning", "The Educator", "Skill Builder", "TED Audio"
    ],
    "News": [
        "Daily Briefing", "World Update", "The Headlines", "News Roundup",
        "Breaking Down", "The Morning Report", "Global Pulse"
    ],
    "Sports": [
        "Game Day", "The Scoreboard", "Sports Analytics", "The Dugout",
        "Court Side", "The Playbook", "Athlete's Mind"
    ],
    "Music": [
        "Sound Check", "The Vinyl Hour", "Beat Drop", "Music Theory 101",
        "Behind the Track", "Frequency", "The Listening Room"
    ],
    "Society & Culture": [
        "Culture Shock", "The Social Hour", "Modern Life", "Perspectives",
        "The Human Story", "Community Voices", "Cultural Lens"
    ],
    "History": [
        "Time Machine", "History Bites", "The Archive", "Past Tense",
        "Forgotten Stories", "Century Marks", "The Historian"
    ],
    "Arts": [
        "The Canvas", "Art Insider", "Creative Pulse", "Design Matters",
        "The Gallery Walk", "Artistic License", "Color Theory"
    ],
    "Fiction": [
        "Story Hour", "The Narrator", "Fictional Worlds", "Plot Twist",
        "Tale Spinners", "Imagined Realms", "Short Story Long"
    ],
    "Self-Improvement": [
        "Better Every Day", "The Growth Mindset", "Level Up Life",
        "Habit Forge", "The Optimist", "Mind Over Matter", "Peak Performance"
    ],
}


def generate_podcasts(n_podcasts: int = 200) -> pd.DataFrame:
    podcasts = []
    podcast_id = 1

    for genre, titles in PODCAST_TEMPLATES.items():
        for title in titles:
            podcasts.append({
                "podcast_id": podcast_id,
                "title": title,
                "genre": genre,
                "description": _generate_description(title, genre),
                "avg_episode_length_min": random.randint(15, 90),
                "total_episodes": random.randint(10, 500),
                "avg_rating": round(random.uniform(3.0, 5.0), 1),
                "subscribers": random.randint(1000, 500000),
            })
            podcast_id += 1

    while len(podcasts) < n_podcasts:
        genre = random.choice(GENRES)
        title = f"{random.choice(['The', 'My', 'Our', 'Daily'])} {genre} {random.choice(['Show', 'Cast', 'Talk', 'Hour'])}"
        podcasts.append({
            "podcast_id": podcast_id,
            "title": title,
            "genre": genre,
            "description": _generate_description(title, genre),
            "avg_episode_length_min": random.randint(15, 90),
            "total_episodes": random.randint(10, 500),
            "avg_rating": round(random.uniform(3.0, 5.0), 1),
            "subscribers": random.randint(1000, 500000),
        })
        podcast_id += 1

    return pd.DataFrame(podcasts[:n_podcasts])


def generate_users(n_users: int = 500) -> pd.DataFrame:
    users = []
    for user_id in range(1, n_users + 1):
        n_preferred = random.randint(2, 4)
        preferred_genres = random.sample(GENRES, n_preferred)

        users.append({
            "user_id": user_id,
            "preferred_genres": "|".join(preferred_genres),
            "avg_listening_hours_per_week": round(random.uniform(1, 20), 1),
            "account_age_months": random.randint(1, 48),
        })

    return pd.DataFrame(users)


def generate_interactions(
    users_df: pd.DataFrame,
    podcasts_df: pd.DataFrame,
    avg_interactions_per_user: int = 30,
) -> pd.DataFrame:
    interactions = []

    for _, user in users_df.iterrows():
        preferred = set(user["preferred_genres"].split("|"))
        n_interactions = random.randint(
            avg_interactions_per_user // 2,
            avg_interactions_per_user * 2
        )

        for _ in range(n_interactions):
            # 70% preferred genre, 30% random exploration
            if random.random() < 0.7:
                genre_pool = podcasts_df[podcasts_df["genre"].isin(preferred)]
            else:
                genre_pool = podcasts_df

            if genre_pool.empty:
                genre_pool = podcasts_df

            podcast = genre_pool.sample(1).iloc[0]

            is_preferred = podcast["genre"] in preferred
            base_rating = 3.8 if is_preferred else 2.8
            rating = min(5.0, max(1.0, round(
                np.random.normal(base_rating, 0.8), 1
            )))

            listen_pct = min(100, max(5, int(
                np.random.normal(70 if is_preferred else 45, 20)
            )))

            interactions.append({
                "user_id": user["user_id"],
                "podcast_id": podcast["podcast_id"],
                "rating": rating,
                "listen_percentage": listen_pct,
                "episodes_listened": random.randint(1, min(20, podcast["total_episodes"])),
            })

    return pd.DataFrame(interactions)


def _generate_description(title: str, genre: str) -> str:
    templates = [
        f"A {genre.lower()} podcast exploring the latest trends and stories. {title} brings you weekly deep dives.",
        f"{title} covers everything {genre.lower()} — from breaking news to expert interviews.",
        f"Join us on {title} for engaging {genre.lower()} discussions that matter to you.",
        f"Your go-to source for {genre.lower()} content. {title} delivers insights every week.",
        f"{title} — where {genre.lower()} meets curiosity. New episodes weekly.",
    ]
    return random.choice(templates)


def build_dataset(
    n_podcasts: int = 200,
    n_users: int = 500,
    output_dir: str = "data/raw",
    seed: int = 42,
) -> dict[str, pd.DataFrame]:
    random.seed(seed)
    np.random.seed(seed)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    podcasts = generate_podcasts(n_podcasts)
    users = generate_users(n_users)
    interactions = generate_interactions(users, podcasts)

    podcasts.to_csv(output_path / "podcasts.csv", index=False)
    users.to_csv(output_path / "users.csv", index=False)
    interactions.to_csv(output_path / "interactions.csv", index=False)

    print(f"Generated {len(podcasts)} podcasts, {len(users)} users, {len(interactions)} interactions")
    print(f"Saved to {output_path.resolve()}")

    return {"podcasts": podcasts, "users": users, "interactions": interactions}


if __name__ == "__main__":
    build_dataset()
