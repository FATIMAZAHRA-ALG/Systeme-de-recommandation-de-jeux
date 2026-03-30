import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Système de recommandation", layout="wide")

# ---------------- STYLE MODERNE (BLEU + ROSE ÉQUILIBRÉ) ----------------
st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #f8fafc, #eef2ff); }

h1, h2, h3 { color: #1e293b; }

.card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 8px 20px rgba(0,0,0,0.05);
}

.metric { color: #2563eb; font-size: 24px; font-weight: 600; }
.label { color: #64748b; font-size: 13px; }

.section {
    background: linear-gradient(135deg, #dbeafe, #fce7f3);
    padding: 15px;
    border-radius: 12px;
}

.dashboard {
    background: linear-gradient(135deg, #e0f2fe, #fdf2f8);
    padding: 15px;
    border-radius: 12px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #dbeafe, #fce7f3);
}

.section {
    background: linear-gradient(135deg, #dbeafe, #fce7f3);
    padding: 15px;
    border-radius: 12px;
}

.game-card {
    background: linear-gradient(135deg, #e0f2fe, #fce7f3);
    padding: 10px;
    border-radius: 12px;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    box-shadow: 0 6px 14px rgba(59,130,246,0.08);
}

.game-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 22px rgba(236,72,153,0.12);
}

.game-link {
    display: inline-block;
    margin-top: 10px;
    padding: 8px 14px;
    background: linear-gradient(135deg, #60a5fa, #f9a8d4);
    color: white !important;
    text-decoration: none !important;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    border: none;
}

.game-link:hover {
    text-decoration: none !important;
    opacity: 0.9;
}

.game-link:hover {
    text-decoration: none;
    opacity: 0.9;
}

.game-meta {
    color: #475569;
    font-size: 13px;
    margin-top: 6px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- CONFIG ----------------
CLUSTER_LABELS = {
    0: "Joueur régulier",
    1: "Joueur intensif",
    2: "Joueur occasionnel"
}

CLUSTER_DESCRIPTIONS = {
    0: "Engagement moyen à élevé",
    1: "Très actif avec beaucoup d'heures",
    2: "Faible activité"
}

GAME_LINKS = {
    "Dota 2": "https://store.steampowered.com/app/570/",
    "CS:GO": "https://store.steampowered.com/app/730/",
    "Team Fortress 2": "https://store.steampowered.com/app/440/",
    "Left 4 Dead 2": "https://store.steampowered.com/app/550/",
    "Garry's Mod": "https://store.steampowered.com/app/4000/",
    "Skyrim": "https://store.steampowered.com/app/72850/",
    "Portal 2": "https://store.steampowered.com/app/620/",
    "Elden Ring": "https://store.steampowered.com/app/1245620/",
    "Unturned": "https://store.steampowered.com/app/304930/",
    "Stardew Valley": "https://store.steampowered.com/app/413150/",
    "Among Us": "https://store.steampowered.com/app/945360/"
}

GAME_IMAGES = {
    "Dota 2": "https://cdn.cloudflare.steamstatic.com/steam/apps/570/header.jpg",
    "CS:GO": "https://cdn.cloudflare.steamstatic.com/steam/apps/730/header.jpg",
    "Team Fortress 2": "https://cdn.cloudflare.steamstatic.com/steam/apps/440/header.jpg",
    "Left 4 Dead 2": "https://cdn.cloudflare.steamstatic.com/steam/apps/550/header.jpg",
    "Garry's Mod": "https://cdn.cloudflare.steamstatic.com/steam/apps/4000/header.jpg",
    "Skyrim": "https://cdn.cloudflare.steamstatic.com/steam/apps/72850/header.jpg",
    "Portal 2": "https://cdn.cloudflare.steamstatic.com/steam/apps/620/header.jpg",
    "Elden Ring": "https://cdn.cloudflare.steamstatic.com/steam/apps/1245620/header.jpg",
    "Unturned": "https://cdn.cloudflare.steamstatic.com/steam/apps/304930/header.jpg",
    "Stardew Valley": "https://cdn.cloudflare.steamstatic.com/steam/apps/413150/header.jpg",
    "Among Us": "https://cdn.cloudflare.steamstatic.com/steam/apps/945360/header.jpg"
}

RECOMMENDATIONS = {
    0: ["Dota 2", "CS:GO", "Team Fortress 2", "Left 4 Dead 2", "Garry's Mod"],
    1: ["Dota 2", "CS:GO", "Skyrim", "Portal 2", "Elden Ring"],
    2: ["Unturned", "CS:GO", "Garry's Mod", "Stardew Valley", "Among Us"]
}

# ---------------- DATA ----------------
@st.cache_data
def load_data():
    base_dir = os.path.dirname(__file__)

    features = pd.read_csv(os.path.join(base_dir, "player_features.csv"), header=None,
        names=["user_id", "total_hours", "total_games", "total_purchases", "avg_hours"])

    clusters = pd.read_csv(os.path.join(base_dir, "player_clusters.csv"), header=None,
        names=["cluster", "user_id"])

    clusters = clusters[["user_id", "cluster"]]

    for col in features.columns:
        features[col] = pd.to_numeric(features[col], errors="coerce")

    for col in clusters.columns:
        clusters[col] = pd.to_numeric(clusters[col], errors="coerce")

    features = features.dropna(subset=["user_id"])
    clusters = clusters.dropna(subset=["user_id"])

    return pd.merge(features, clusters, on="user_id")

# ---------------- LOAD ----------------
data = load_data()

# ---------------- SIDEBAR ----------------
st.sidebar.title("Navigation")
page = st.sidebar.radio("", ["Accueil", "Tableau de bord", "Profil joueur"])

# ---------------- ACCUEIL ----------------
if page == "Accueil":
    st.title("Système de recommandation de jeux")

    st.markdown("""
    <div class='section'>
    Plateforme intelligente permettant de recommander des jeux selon le comportement des joueurs.
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Jeux populaires")
    cols = st.columns(3)

    for i, game in enumerate(list(GAME_IMAGES.keys())[:6]):
        cols[i % 3].markdown(f"""
        <div class='game-card'>
            <img src='{GAME_IMAGES[game]}' width='100%'>
            <p><b>{game}</b></p>
            <a class='game-link' href='{GAME_LINKS[game]}' target='_blank'>Découvrir le jeu</a>
        </div>
        """, unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
elif page == "Tableau de bord":
    st.markdown("<div class='dashboard'><h2>Tableau de bord</h2></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    col1.markdown(f"<div class='card'><div class='label'>Joueurs</div><div class='metric'>{data['user_id'].nunique()}</div></div>", unsafe_allow_html=True)
    col2.markdown(f"<div class='card'><div class='label'>Heures moyennes</div><div class='metric'>{data['total_hours'].mean():.1f}</div></div>", unsafe_allow_html=True)
    col3.markdown(f"<div class='card'><div class='label'>Jeux moyens</div><div class='metric'>{data['total_games'].mean():.1f}</div></div>", unsafe_allow_html=True)

    st.subheader("Analyse des joueurs")
    st.dataframe(data.sort_values("total_hours", ascending=False).head(10))

# ---------------- PROFIL ----------------
elif page == "Profil joueur":
    st.title("Profil joueur")

    user = st.selectbox("Choisir un joueur", sorted(data["user_id"].unique()))
    u = data[data["user_id"] == user].iloc[0]

    cluster = int(u["cluster"])

    st.markdown(f"<div class='card'><h3>{CLUSTER_LABELS[cluster]}</h3><p>{CLUSTER_DESCRIPTIONS[cluster]}</p></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("Heures", u["total_hours"])
    col2.metric("Jeux", int(u["total_games"]))
    col3.metric("Achats", int(u["total_purchases"]))

    st.subheader("Jeux recommandés")

    cols = st.columns(3)
    for i, game in enumerate(RECOMMENDATIONS[cluster]):
        cols[i % 3].markdown(f"""
        <div class='game-card'>
            <img src='{GAME_IMAGES[game]}' width='100%'>
            <p><b>{game}</b></p>
                        <a class='game-link' href='{GAME_LINKS[game]}' target='_blank'>Découvrir le jeu le jeu</a>
        </div>
        """, unsafe_allow_html=True)
