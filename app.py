"""PrepGenie AI. Start with:  python app.py   then open http://localhost:5000"""
import threading

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from database import create_tables
from pipeline.companies import free_samples
from routes.admin import admin_routes
from routes.accounts import account_routes, prepare
from routes.challenges import challenge_routes
from routes.chat import chat_routes
from routes.code import code_routes
from routes.google import google_routes
from routes.mock import mock_routes
from routes.pages import page_routes
from routes.payments import payment_routes
from routes.interview import interview_routes
from routes.plan import plan_routes
from routes.practice import practice_routes
from routes.profile import profile_routes
from routes.stats import stats_routes
from routes.english import english_routes
from routes.tools import tool_routes
from routes.topics import topic_routes
from routes.upload import upload_routes
from routes.voice import voice_routes


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 200_000        # refuse very large requests
    # Keep the sections in our own order. Jinja sorts them by name unless we say no.
    app.jinja_env.policies["json.dumps_kwargs"] = {"sort_keys": False}
    create_tables()
    prepare(app)
    for routes in (account_routes, page_routes, topic_routes, practice_routes, mock_routes, stats_routes, upload_routes, code_routes, challenge_routes, chat_routes, payment_routes, plan_routes, interview_routes, profile_routes, admin_routes, tool_routes, google_routes, voice_routes, english_routes):
        app.register_blueprint(routes)

    @app.after_request
    def security_headers(response):
        # The browser may only run our own files. Even if bad text got in, it could not run.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; connect-src 'self' wss://generativelanguage.googleapis.com; img-src 'self' data:; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'")
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"        # nothing private stays in the browser after logging out
        return response

    @app.errorhandler(Exception)
    def show_error(error):
        code, message = 500, "Something went wrong. See the terminal for details."
        if isinstance(error, HTTPException):
            code, message = error.code, error.description
        else:
            app.logger.exception("Unexpected error")
        if request.path.startswith("/api/"):
            return jsonify(error=message), code
        return render_template("error.html", code=code, message=message), code

    return app


if __name__ == "__main__":
    # 127.0.0.1 means only this computer can open the website.
    # The company sets are made in the background, so that the first page does not have to wait for them.
    threading.Thread(target=free_samples, daemon=True).start()
    create_app().run(host="127.0.0.1", port=5000, threaded=True)
