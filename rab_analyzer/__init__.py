from pathlib import Path

from flask import Flask, render_template

from .dataset import prepare_dataset
from .db import close_db


def create_app(config=None):
    app = Flask(__name__)
    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)
    app.config["DATABASE"] = instance_path / "rab_analyzer.sqlite3"
    app.config["DATASET_ROOT"] = Path(app.root_path).parent / "data"
    if config is not None:
        app.config.update(config)

    app.teardown_appcontext(close_db)
    app.cli.add_command(prepare_dataset)

    @app.get("/")
    def index():
        return render_template("index.html")

    return app
