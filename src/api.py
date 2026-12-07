from flask import Flask, jsonify

app = Flask(__name__)


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


@app.route("/mood")
def mood():
    return jsonify(mood=read("mood.txt", "neutral"), clock=read("clock.txt"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)