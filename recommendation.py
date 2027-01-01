
import pickle

movies = pickle.load(open('model/movies.pkl', 'rb'))

similarity = pickle.load(open('model/similarity.pkl', 'rb'))

print("Recommendation model loaded successfully!")

print("Total Movies:", len(movies))
print("Columns:", movies.columns.tolist())


# Content-Based Movie Recommendation
def recommend(movie):

    # Find the movie in the dataset
    matching_movies = movies[
        movies['title'].str.strip().str.lower() == movie.strip().lower()
    ]

    # Check whether the movie exists
    if matching_movies.empty:
        print("Movie not found in dataset:", movie)
        return []

    # Get movie index
    movie_index = matching_movies.index[0]

    # Get similarity scores
    distances = similarity[movie_index]

    # Get top 5 similar movies
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for i in movie_list:
        recommendations.append(movies.iloc[i[0]].title)

    return recommendations


# Mood-Based Recommendation
mood_genres = {
    'Happy': ['Comedy', 'Family', 'Animation'],
    'Sad': ['Drama', 'Romance'],
    'Romantic': ['Romance'],
    'Bored': ['Adventure', 'Mystery', 'Thriller'],
    'Stressed': ['Comedy', 'Family', 'Animation'],
    'Excited': ['Action', 'Science Fiction', 'Thriller']
}


# Weighted Rating Calculation
C = movies['vote_average'].mean()
m = movies['vote_count'].quantile(0.70)


def weighted_rating(row):

    v = row['vote_count']
    R = row['vote_average']

    return (v / (v + m)) * R + (m / (v + m)) * C


# Recommend Movies Based on Mood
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


# Display Mood-Based Recommendations
for mood in mood_genres:

    print("\n", mood.upper(), "MOVIES")

    print(
        recommend_by_mood(mood)[
            ['title', 'weighted_rating']
        ]
    )


