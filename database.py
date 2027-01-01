import sqlite3


def create_table():

    con = sqlite3.connect("moodflix.db")

    # Users table
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT,
            email TEXT UNIQUE,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # Favourites table
    con.execute("""
        CREATE TABLE IF NOT EXISTS favourites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            movie_title TEXT,
            UNIQUE(username, movie_title)
        )
    """)
        # Reviews table
    con.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            movie_id INTEGER,
            movie_title TEXT,
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            review TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(username, movie_id)
        )
    """)

    con.commit()
    con.close()



def register_user(fullname, email, username, password):

    con = sqlite3.connect("moodflix.db")

    con.execute("""
        INSERT INTO users (fullname, email, username, password)
        VALUES (?, ?, ?, ?)
    """, (fullname, email, username, password))

    con.commit()
    con.close()
def get_user(username):

    con = sqlite3.connect("moodflix.db")

    cursor = con.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    con.close()

    return user   

def add_favourite(username, movie_title):

    con = sqlite3.connect("moodflix.db")

    try:
        con.execute("""
            INSERT INTO favourites (username, movie_title)
            VALUES (?, ?)
        """, (username, movie_title))

        con.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        con.close()
def get_favourites(username):

    con = sqlite3.connect("moodflix.db")

    cursor = con.cursor()

    cursor.execute("""
        SELECT movie_title FROM favourites
        WHERE username = ?
    """, (username,))

    movies = cursor.fetchall()

    con.close()

    return movies

def remove_favourite(username, movie_title):

    con = sqlite3.connect("moodflix.db")

    con.execute("""
        DELETE FROM favourites
        WHERE username = ? AND movie_title = ?
    """, (username, movie_title))

    con.commit()
    con.close()
# Add a movie review
def add_review(username, movie_id, movie_title, rating, review):

    con = sqlite3.connect("moodflix.db")

    con.execute("""
        INSERT INTO reviews (username, movie_id, movie_title, rating, review)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(username, movie_id)
        DO UPDATE SET
            rating = excluded.rating,
            review = excluded.review,
            created_at = CURRENT_TIMESTAMP
    """, (username, movie_id, movie_title, rating, review))

    con.commit()
    con.close()


# Get reviews for a movie
def get_reviews(movie_id):

    con = sqlite3.connect("moodflix.db")

    cursor = con.cursor()

    cursor.execute("""
        SELECT username, rating, review, created_at
        FROM reviews
        WHERE movie_id = ?
        ORDER BY created_at DESC
    """, (movie_id,))

    reviews = cursor.fetchall()

    con.close()

    return reviews
def get_user_reviews(username):

    con = sqlite3.connect("moodflix.db")

    cursor = con.cursor()

    cursor.execute("""
        SELECT movie_id, movie_title, rating, review, created_at
        FROM reviews
        WHERE username = ?
        ORDER BY created_at DESC
    """, (username,))

    reviews = cursor.fetchall()

    con.close()

    return reviews     