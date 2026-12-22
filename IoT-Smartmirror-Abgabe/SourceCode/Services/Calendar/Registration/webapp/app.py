from flask import Flask, render_template, request

from ..registration_logic import register_calendar, validate


def create_app() -> Flask:
    app = Flask(__name__)

    @app.route("/", methods=["GET", "POST"])
    def index():
        message = None
        success = False

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            url = request.form.get("url", "").strip()

            # Eingaben validieren
            valid, message = validate(name, url)

            if valid:
                try:
                    register_calendar(name, url)

                    message = "Calendar successfully registered."
                    success = True

                except (ValueError, OSError):
                    message = "Something went wrong saving the calendar."

        return render_template(
            "index.html",
            message=message,
            success=success
        )

    return app


if __name__ == "__main__":
    app = create_app()

    app.run(
        host="0.0.0.0",
        port=8765,
        debug=False,
        use_reloader=False
    )
