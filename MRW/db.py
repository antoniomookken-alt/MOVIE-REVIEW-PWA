import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = "./.database/mrw.db"

def GetDB():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


# -----------------------------
# USERS
# -----------------------------

def CheckLogin(username, password):
    db = GetDB()
    user = db.execute(
        "SELECT * FROM Users WHERE username=? COLLATE NOCASE",
        (username,)
    ).fetchone()
    db.close()

    if user is not None and check_password_hash(user['password'], password):
        return user
    return None


def RegisterUser(username, password):
    if not username or not password:
        return False

    db = GetDB()
    hash_pw = generate_password_hash(password)
    db.execute(
        "INSERT INTO Users(username, password) VALUES(?, ?)",
        (username, hash_pw)
    )
    db.commit()
    db.close()
    return True


# -----------------------------
# MOVIES
# -----------------------------

def GetAllMovies():
    db = GetDB()
    movies = db.execute("SELECT * FROM Movies").fetchall()
    db.close()
    return movies


def GetMovie(title):
    db = GetDB()
    movie = db.execute(
        "SELECT * FROM Movies WHERE title=?",
        (title,)
    ).fetchone()
    db.close()
    return movie


# -----------------------------
# REVIEWS
# -----------------------------

def AddReview(movie_title, review_text, rating, user_id=None):
    if not movie_title or not review_text or rating is None:
        return False

    db = GetDB()
    db.execute("""
        INSERT INTO Reviews(movie_title, review_text, rating, user_id)
        VALUES (?, ?, ?, ?)
    """, (movie_title, review_text, rating, user_id))
    db.commit()
    db.close()
    return True


def GetAllReviews():
    db = GetDB()
    reviews = db.execute("""
        SELECT Reviews.id, Reviews.movie_title, Reviews.review_text,
               Reviews.rating, Reviews.created_at, Users.username
        FROM Reviews
        LEFT JOIN Users ON Reviews.user_id = Users.id
        ORDER BY created_at DESC
    """).fetchall()
    db.close()
    return reviews


def GetReviewsForMovie(title):
    db = GetDB()
    reviews = db.execute("""
        SELECT Reviews.*, Users.username
        FROM Reviews
        LEFT JOIN Users ON Reviews.user_id = Users.id
        WHERE movie_title=?
        ORDER BY created_at DESC
    """, (title,)).fetchall()
    db.close()
    return reviews


# -----------------------------
# INITIALIZATION (optional)
# -----------------------------

def InitReviewsTable():
    db = GetDB()
    db.execute("""
        CREATE TABLE IF NOT EXISTS Reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_title TEXT NOT NULL,
            review_text TEXT NOT NULL,
            rating INTEGER NOT NULL,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES Users(id)
        )
    """)
    db.commit()
    db.close()


if __name__ == "__main__":
    InitReviewsTable()
    print("Reviews table created or already exists.")
