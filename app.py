from flask import Flask, render_template, request, redirect, session, flash
import database
from recommendation import recommend_by_mood
from tmdb import get_movie_poster, get_trending_movies, search_movies, get_movie_details
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)

app.secret_key = "moodflix_secret_key"

# Create database table
database.create_table()


# Home / Registration Page
@app.route('/')
def home():
    return render_template('register.html')



# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        fullname = request.form['fullname']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        try:
            database.register_user(
                fullname,
                email,
                username,
                hashed_password
            )

            # Automatically log in the registered user
            session['username'] = username

            # Redirect to dashboard
            return redirect('/dashboard')

        except Exception as e:

           print("REGISTRATION ERROR:", repr(e))

           flash("Registration failed. Please try again.", "error")

        return redirect('/register')

            

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = database.get_user(username)

        if user and check_password_hash(user[4], password):

            session['username'] = username

            return redirect('/dashboard')

        else:
            return """
            <h3>Invalid username or password!</h3>
            <a href="/login">Try Again</a>
            """

    return render_template('login.html')


# User Dashboard
@app.route('/dashboard')
def dashboard():

    if 'username' in session:

        trending_movies = get_trending_movies()

        return render_template(
            'dashboard.html',
            username=session['username'],
            trending_movies=trending_movies
        )

    return redirect('/login')



@app.route('/mood/<mood>')
def select_mood(mood):

    if 'username' not in session:
        return redirect('/login')

    # Get recommended movies
    result = recommend_by_mood(mood)

    print("RESULT COLUMNS:", result.columns.tolist())

    # Convert dataframe into dictionaries
    movies = result.to_dict('records')

    print("FIRST MOVIE:", movies[0])
    print("MOVIE KEYS:", movies[0].keys())

    # Fetch movie posters
    for movie in movies:
        movie['poster'] = get_movie_poster(movie['title'])

    # Get favourites
    favourites = database.get_favourites(session['username'])
    favourite_titles = [movie[0] for movie in favourites]

    return render_template(
        'recommendations.html',
        movies=movies,
        mood=mood,
        favourite_titles=favourite_titles
    )
# Add Movie to Favourites
@app.route('/add_favourite/<movie_title>')
def add_favourite(movie_title):

    if 'username' not in session:
        return redirect('/login')

    database.add_favourite(
        session['username'],
        movie_title
    )

    return redirect(request.referrer or '/dashboard')

# My Favourites
@app.route('/favourites')
def favourites():

    if 'username' not in session:
        return redirect('/login')

    favourites = database.get_favourites(session['username'])

    movies = []

    for movie in favourites:

        movie_data = {
            'title': movie[0],
            'poster': get_movie_poster(movie[0])
        }

        movies.append(movie_data)

    return render_template('favourites.html', movies=movies)
# Remove Movie from Favourites
@app.route('/remove_favourite/<movie_title>', methods=['POST'])
def remove_favourite(movie_title):

    if 'username' not in session:
        return redirect('/login')

    database.remove_favourite(
        session['username'],
        movie_title
    )

    return redirect('/favourites')
# Logout
@app.route('/logout')
def logout():

    session.pop('username', None)

    return redirect('/login')
# Movie Search
@app.route('/search')
def search():

    if 'username' not in session:
        return redirect('/login')

    query = request.args.get('query', '').strip()

    movies = []

    if query:
        movies = search_movies(query)

    return render_template(
        'search.html',
        movies=movies,
        query=query
    )


# Movie Details and Reviews
@app.route('/movie/<int:movie_id>', methods=['GET', 'POST'])
def movie_details(movie_id):

    if 'username' not in session:
        return redirect('/login')

    movie = get_movie_details(movie_id)

    if not movie:
        return "Movie not found!"

    if request.method == 'POST':

        rating = request.form.get('rating', type=int)
        review = request.form.get('review', '').strip()

        if rating and 1 <= rating <= 5 and review:

            database.add_review(
                session['username'],
                movie_id,
                movie['title'],
                rating,
                review
            )

            return redirect(f'/movie/{movie_id}')

    reviews = database.get_reviews(movie_id)

    return render_template(
        'movie_details.html',
        movie=movie,
        reviews=reviews
    )
@app.route('/my_reviews')
def my_reviews():

    if 'username' not in session:
        return redirect('/login')

    reviews = database.get_user_reviews(session['username'])

    return render_template(
        'my_reviews.html',
        reviews=reviews
    )

if __name__ == '__main__':
    app.run(debug=True)