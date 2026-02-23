from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
# NOTE: production app me is secret ko env variable se lo
app.secret_key = "change-this-secret"


def load_words():
    """word.txt se words load karo (space ya newline se separated)."""
    with open("word.txt", "r", encoding="utf-8") as f:
        data = f.read()
    return data.split()


WORDS = load_words()


def start_new_game():
    """Naya game start karo aur session reset karo."""
    word = random.choice(WORDS).lower()
    session["word"] = word
    session["guess_word"] = "-" * len(word)
    session["guessed_letters"] = []
    session["total_chance"] = 8
    session["hint_letter"] = random.choice(word)
    session["game_over"] = False
    session["result"] = None  # "win" ya "lose"
    session["started"] = True


@app.route("/", methods=["GET", "POST"])
def index():
    # pehli baar aane par started flag false rakho
    if "started" not in session:
        session["started"] = False

    message = ""

    if request.method == "POST":
        action = request.form.get("action")

        # pehle "Play" / "New Game" button handle karo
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
                        message = f'You won! The word was "{word}".'
                else:
                    session["total_chance"] -= 1
                    if session["total_chance"] <= 0:
                        session["game_over"] = True
                        session["result"] = "lose"
                        message = f'You lost. The correct word was "{word}".'
                    else:
                        message = "Wrong guess!"

        elif action == "hint" and session.get("started"):
            # yahan currently 1 chance cut raha hai
            if not session.get("game_over"):
                session["total_chance"] -= 1
                if session["total_chance"] <= 0:
                    session["game_over"] = True
                    session["result"] = "lose"
                    message = (
                        f'You used a hint and lost. '
                        f'The correct word was "{session["word"]}".'
                    )
                else:
                    message = (
                        f'One letter is: "{session["hint_letter"]}". '
                        f'Chances left: {session["total_chance"]}.'
                    )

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

