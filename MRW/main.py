from flask import Flask, render_template, request, session, redirect
import db

app = Flask(__name__)
app.secret_key = "mrw"

@app.route("/")
def Home():
    movies = db.GetAllMovies()
    return render_template("index.html", movies=movies)


@app.route("/login", methods=["GET", "POST"])
def Login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        user = db.CheckLogin(username, password)
        if user:
            session['id'] = user['id'] 
            session['username'] = user['username']
            return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def Logout():
    session.clear()
    return redirect("/")

@app.route("/register", methods=["GET", "POST"])
def Register():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        if db.RegisterUser(username, password):
            return redirect("/")
    return render_template("register.html")

@app.route("/add", methods=["GET", "POST"])
def Add():
    if session.get('username') is None:
        return redirect("/login")

    if request.method == "POST":
        user_id = session.get("id")
        movie_title = request.form.get("movie_title")
        review_text = request.form.get("review_text")
        rating = request.form.get("rating")

        db.AddReview(movie_title, review_text, int(rating), user_id)
        return redirect(f"/movie/{movie_title}")

    movie_title = request.args.get("movie")
    return render_template("add.html", movie_title=movie_title)

@app.route("/movie/<title>")
def MoviePage(title):
    movie = db.GetMovie(title)
    reviews = db.GetReviewsForMovie(title)
    movies = db.GetAllMovies()   # <-- ADD THIS
    return render_template("movie.html", movie=movie, reviews=reviews, movies=movies)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
