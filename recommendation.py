import pickle

movies = pickle.load(open('model/movies.pkl', 'rb'))

similarity = pickle.load(open('model/similarity.pkl', 'rb'))

print("Recommendation model loaded successfully!")

print("Total Movies:", len(movies))
print("Columns:", movies.columns.tolist())
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for i in movie_list:
        recommendations.append(movies.iloc[i[0]].title)

    return recommendations
mood_genres = {
    'Happy': ['Comedy', 'Family', 'Animation'],
    'Sad': ['Drama', 'Romance'],
    'Romantic': ['Romance'],
    'Bored': ['Adventure', 'Mystery', 'Thriller'],
    'Stressed': ['Comedy', 'Family', 'Animation'],
    'Excited': ['Action', 'Science Fiction', 'Thriller']
}
C = movies['vote_average'].mean()
m = movies['vote_count'].quantile(0.70)

def weighted_rating(row):
    v = row['vote_count']
    R = row['vote_average']

    return (v / (v + m)) * R + (m / (v + m)) * C
def recommend_by_mood(mood):

    selected_genres = mood_genres[mood]

    recommended_movies = movies[
        movies['genres'].apply(
            lambda genres: any(genre in genres for genre in selected_genres)
        )
    ].copy()

    recommended_movies['weighted_rating'] = recommended_movies.apply(
        weighted_rating, axis=1
    )

    recommended_movies = recommended_movies.sort_values(
        by='weighted_rating',
        ascending=False
    )
    print(movies.columns)
    return recommended_movies[
    ['movie_id', 'title', 'genres', 'vote_average', 'vote_count', 'weighted_rating']
].head(20)
for mood in mood_genres:
    print("\n", mood.upper(), "MOVIES")
    print(recommend_by_mood(mood)[['title', 'weighted_rating']])

