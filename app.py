import pickle
import streamlit as st
import requests


# Fetch movie poster from TMDB
def fetch_poster(movie_id, retries=3):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=dddbe784d2ed83f3360cd12a42a0b0d8&language=en-US"

    for attempt in range(retries):
        try:
            data = requests.get(url, timeout=10)
            if data.status_code == 200:
                data = data.json()
                if data.get("poster_path"):
                    return "https://image.tmdb.org/t/p/w500/" + data["poster_path"]
            return ""
        except requests.exceptions.RequestException as e:
            print(f"Error fetching poster for movie_id {movie_id} (attempt {attempt + 1}): {e}")
            if attempt == retries - 1:
                return ""
            continue

    return ""


# Recommend movies
def recommend(movie):
    movie_index = movies[movies["title"] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].id

        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))

    return recommended_movie_names, recommended_movie_posters


# -------------------- Load Files --------------------

movies = pickle.load(open("movies_dict.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

movie_list = movies["title"].values

# -------------------- Streamlit UI --------------------

st.set_page_config(layout="wide")

# Black background + white text styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #000000;
        color: #FFFFFF;
    }
    h1, h2, h3, p, label, .stMarkdown, .stSelectbox label {
        color: #FFFFFF !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #1a1a1a;
        color: #FFFFFF;
    }
    .stButton > button {
        background-color: #222222;
        color: #FFFFFF;
        border: 1px solid #444444;
    }
    .stButton > button:hover {
        background-color: #333333;
        border: 1px solid #666666;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🎬 Movie Recommender System")

selected_movie = st.selectbox(
    "Select a movie",
    movie_list
)

if st.button("Recommend"):

    names, posters = recommend(selected_movie)

    placeholder_img = "https://placehold.co/300x450?text=No+Image"

    cols = st.columns(5)

    for col, name, poster in zip(cols, names, posters):
        with col:
            st.markdown(
                f"""
                <div style="height: 60px; display: flex; align-items: center; justify-content: center; text-align: center; color: white;">
                    <strong>{name}</strong>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.image(poster if poster else placeholder_img, use_container_width=True)