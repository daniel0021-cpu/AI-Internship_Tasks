from flask import Flask, render_template, request
import requests

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/translate", methods=["POST"])
def translate():

    text = request.form.get("text")
    source = request.form.get("source")
    target = request.form.get("target")

    try:
        url = "https://api.mymemory.translated.net/get"

        response = requests.get(
            url,
            params={
                "q": text,
                "langpair": f"{source}|{target}"
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        translated_text = data["responseData"]["translatedText"]

    except requests.RequestException:
        translated_text = "Translation service unavailable. Please try again."

    except (KeyError, ValueError):
        translated_text = "Could not process the translation."

    return render_template(
        "index.html",
        translated_text=translated_text
    )


if __name__ == "__main__":
    app.run(debug=True)