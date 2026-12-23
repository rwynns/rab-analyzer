from pathlib import Path

from flask import Flask, render_template, request

from .data_views import local_number, read_data_views
from .dataset import prepare_dataset
from .db import close_db, get_db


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
    app.add_template_filter(local_number)

    @app.get("/")
    def index():
        view = request.args.get("view", "dataset")
        if view not in {"dataset", "preprocessing", "transaksi"}:
            view = "dataset"
        data = read_data_views(get_db(), request.args.get("doc"), request.args.get("group"))
        return render_template("index.html", initial_view=view, **data)

    return app
