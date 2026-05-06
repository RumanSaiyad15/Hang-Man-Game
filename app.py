import os
import random
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)

# PythonAnywhere deployment ke liye Secret Key robust rakhein
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "hangman-game-premium-secret-99")

# File paths ko absolute banayein taaki PythonAnywhere par issue na ho
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORD_FILE_PATH = os.path.join(BASE_DIR, "word.txt")

def load_words():
    """word.txt se words load karo (space ya newline se separated)."""
    try:
        if not os.path.exists(WORD_FILE_PATH):
            # Agar file nahi milti to fallback words
            return ["apple", "banana", "orange", "computer", "python", "flask", "premium"]
        
        with open(WORD_FILE_PATH, "r", encoding="utf-8") as f:
            data = f.read()
        return data.split()
    except Exception:
        return ["hangman", "game", "coding"]

WORDS = load_words()

def start_new_game():
    """Naya game start karo aur session reset karo."""
    if not WORDS:
        word = "hangman"
    else:
        word = random.choice(WORDS).lower()
        
    session["word"] = word
    session["guess_word"] = "-" * len(word)
    session["guessed_letters"] = []
    session["total_chance"] = 8  # User requirement: 8 chances
    session["game_over"] = False
    session["result"] = None
    session["started"] = True

@app.route("/", methods=["GET", "POST"])
def index():
    if "started" not in session:
        session["started"] = False

    message = ""

    if request.method == "POST":
        action = request.form.get("action")

        if action in ("play", "new_game"):
            start_new_game()

        elif action == "guess" and session.get("started"):
            letter = request.form.get("letter", "").lower().strip()

            if not letter:
                message = "Please enter a letter."
            elif session.get("game_over"):
                pass
            elif letter in session["guessed_letters"]:
                message = "You already guessed this letter!"
            else:
                guessed = session["guessed_letters"]
                guessed.append(letter)
                session["guessed_letters"] = guessed

                word = session["word"]
                guess_word = list(session["guess_word"])

                if letter in word:
                    for i, ch in enumerate(word):
                        if ch == letter:
                            guess_word[i] = letter
                    session["guess_word"] = "".join(guess_word)

                    if session["guess_word"] == word:
                        session["game_over"] = True
                        session["result"] = "win"
                        message = f'Victory! The word was "{word.upper()}".'
                else:
                    session["total_chance"] -= 1
                    if session["total_chance"] <= 0:
                        session["game_over"] = True
                        session["result"] = "lose"
                        message = f'Game Over! The correct word was "{word.upper()}".'
                    else:
                        message = "Oops! Wrong guess."

        elif action == "hint" and session.get("started"):
            if not session.get("game_over"):
                word = session["word"]
                guess_word = list(session["guess_word"])
                
                # Find letters not yet revealed
                remaining_indices = [i for i, char in enumerate(guess_word) if char == "-"]
                
                if remaining_indices and session["total_chance"] > 1:
                    idx = random.choice(remaining_indices)
                    hint_char = word[idx]
                    
                    # Update all occurrences of this letter
                    for i, ch in enumerate(word):
                        if ch == hint_char:
                            guess_word[i] = hint_char
                    
                    session["guess_word"] = "".join(guess_word)
                    
                    # Add to guessed letters if not already there
                    guessed = session["guessed_letters"]
                    if hint_char not in guessed:
                        guessed.append(hint_char)
                    session["guessed_letters"] = guessed
                    
                    session["total_chance"] -= 1
                    message = f'Hint used! One letter revealed.'
                    
                    # Check if hint finished the word
                    if session["guess_word"] == word:
                        session["game_over"] = True
                        session["result"] = "win"
                else:
                    message = "Not enough chances for a hint!"

        elif action == "exit":
            session.clear()
            return redirect(url_for("index"))

    return render_template(
        "index.html",
        guess_word=session.get("guess_word", ""),
        total_chance=session.get("total_chance", 0),
        guessed_letters=session.get("guessed_letters", []),
        game_over=session.get("game_over", False),
        result=session.get("result", None),
        started=session.get("started", False),
        message=message,
    )

if __name__ == "__main__":
    app.run(debug=True)

