from flask import Flask, render_template, request, session, redirect, url_for
import random
import sqlite3

app = Flask(__name__)
app.secret_key = "number_guessing_game_secret"

# Create database
def create_database():
    conn = sqlite3.connect("game.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS game_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempts INTEGER,
            result TEXT
        )
    """)
    conn.commit()
    conn.close()

# Start a new game
def new_game():
    session["number"] = random.randint(1, 100)
    session["attempts"] = 0
    session["message"] = "Guess a number between 1 and 100!"
    session["won"] = False

@app.route("/", methods=["GET", "POST"])
def home():

    if "number" not in session:
        new_game()

    if request.method == "POST" and not session["won"]:
        guess = request.form.get("guess", "").strip()

        if not guess.isdigit():
            session["message"] = "Please enter a valid number!"

        elif not 1 <= int(guess) <= 100:
            session["message"] = "Enter a number between 1 and 100!"

        else:
            guess = int(guess)
            session["attempts"] += 1

            if guess < session["number"]:
                session["message"] = "Too Low! Try a Higher Number."

            elif guess > session["number"]:
                session["message"] = "Too High! Try a Lower Number."

            else:
                session["message"] = "Congratulations! You Won!"
                session["won"] = True

                conn = sqlite3.connect("game.db")
                conn.execute(
                    "INSERT INTO game_results (attempts, result) VALUES (?, ?)",
                    (session["attempts"], "Won")
                )
                conn.commit()
                conn.close()

    return render_template(
        "index.html",
        message=session["message"],
        attempts=session["attempts"],
        won=session["won"]
    )

@app.route("/restart")
def restart():
    new_game()
    return redirect(url_for("home"))

if __name__ == "__main__":
    create_database()
    app.run(debug=True)