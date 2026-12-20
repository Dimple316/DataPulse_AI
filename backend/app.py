
import uuid
from pathlib import Path
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    abort,
    session
)

from werkzeug.utils import secure_filename

from config import Config

from services.dataset_service import (
    load_dataset,
    generate_basic_profile,
    get_dataset_preview
)

from services.auth_service import (
    initialize_auth_database,
    create_user,
    verify_user,
    save_dataset_record,
    get_user_datasets,
    get_user_dataset
)

# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static")
)

app.config.from_object(Config)

app.config["SECRET_KEY"] = (
    "datapulse-local-secret-change-before-deployment"
)

initialize_auth_database()


# --------------------------------------------------
# LOGIN PROTECTION
# --------------------------------------------------

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


# --------------------------------------------------
# REGISTER
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("home"))

    error = None
    name = ""
    email = ""

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if password != confirm_password:
            error = "Passwords do not match."

        elif len(name) > 100:
            error = "Name must be 100 characters or fewer."

        else:
            success, message = create_user(
                name,
                email,
                password
            )

            if success:
                return redirect(url_for("login"))

            error = message

    return render_template(
        "register.html",
        error=error,
        name=name,
        email=email
    )


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("home"))

    error = None
    email = ""

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = verify_user(email, password)

        if user:

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]

            return redirect(url_for("home"))

        error = "Invalid email or password."

    return render_template(
        "login.html",
        error=error,
        email=email
    )


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("login"))


# --------------------------------------------------
# DATASET HELPERS
# --------------------------------------------------

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in app.config["ALLOWED_EXTENSIONS"]
    )


def get_dataset(dataset_id):
    """Retrieve a dataset belonging to the logged-in user."""

    if not dataset_id or Path(dataset_id).name != dataset_id:
        abort(404)

    record = get_user_dataset(
        session["user_id"],
        dataset_id
    )

    if not record:
        abort(404)

    file_path = Path(app.config["UPLOAD_FOLDER"]) / dataset_id

    if not file_path.is_file():
        abort(404)

    try:
        return load_dataset(file_path), file_path

    except Exception:
        app.logger.exception("Dataset could not be loaded.")
        abort(400)

# --------------------------------------------------
# OVERVIEW / HOME
# --------------------------------------------------

@app.route("/")
@login_required
def home():

    return render_template(
        "index.html",
        active_page="overview"
    )


# --------------------------------------------------
# DATASET EXPLORER
# --------------------------------------------------

@app.route("/dataset/<dataset_id>")
@login_required
def dataset_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    return render_template(
        "dataset.html",
        active_page="dataset",
        dataset_id=dataset_id,
        filename=file_path.name.split("_", 1)[-1],
        profile=generate_basic_profile(df),
        preview=get_dataset_preview(df)
    )


# --------------------------------------------------
# DATA QUALITY
# --------------------------------------------------

@app.route("/quality/<dataset_id>")
@login_required
def quality_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    return render_template(
        "quality.html",
        active_page="quality",
        dataset_id=dataset_id,
        filename=file_path.name.split("_", 1)[-1],
        profile=generate_basic_profile(df)
    )


# --------------------------------------------------
# VISUAL ANALYTICS
# --------------------------------------------------

@app.route("/visual-analytics/<dataset_id>")
@login_required
def visual_analytics_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    from services.visualization_service import generate_visualizations

    charts = generate_visualizations(df)

    return render_template(
        "visual_analytics.html",
        active_page="analytics",
        dataset_id=dataset_id,
        filename=file_path.name.split("_", 1)[-1],
        charts=charts
    )


# --------------------------------------------------
# AI INSIGHTS
# --------------------------------------------------

@app.route("/ai-insights/<dataset_id>")
@login_required
def ai_insights_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    from services.insights_service import generate_insights

    insights = generate_insights(df)

    return render_template(
        "ai_insights.html",
        active_page="insights",
        dataset_id=dataset_id,
        filename=file_path.name.split("_", 1)[-1],
        insights=insights
    )


# --------------------------------------------------
# MACHINE LEARNING
# --------------------------------------------------

@app.route("/machine-learning/<dataset_id>", methods=["GET", "POST"])
@login_required
def machine_learning_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    from services.ml_service import train_model

    result = None
    error = None

    selected_target = ""
    selected_task = ""

    if request.method == "POST":

        selected_target = request.form.get("target", "").strip()
        selected_task = request.form.get("task", "").strip()

        try:
            result = train_model(
                df,
                selected_target,
                selected_task
            )

        except Exception as exc:
            error = str(exc)

    return render_template(
        "machine_learning.html",
        active_page="ml",
        dataset_id=dataset_id,
        filename=file_path.name.split("_", 1)[-1],
        columns=df.columns.tolist(),
        selected_target=selected_target,
        selected_task=selected_task,
        result=result,
        error=error
    )

# --------------------------------------------------
# REPORTS
# --------------------------------------------------

@app.route("/reports/<dataset_id>")
@login_required
def reports_page(dataset_id):

    df, file_path = get_dataset(dataset_id)

    from services.report_service import generate_report_data

    report = generate_report_data(
        df,
        file_path.name.split("_", 1)[-1]
    )

    return render_template(
        "reports.html",
        active_page="reports",
        dataset_id=dataset_id,
        report=report
    )


# --------------------------------------------------
# ANALYSIS HISTORY
# --------------------------------------------------

@app.route("/history")
@login_required
def history_page():

    datasets = get_user_datasets(session["user_id"])

    return render_template(
        "history.html",
        active_page="history",
        dataset_id=None,
        datasets=datasets
    )

# --------------------------------------------------
# DATASET UPLOAD API
# --------------------------------------------------

@app.route("/api/upload", methods=["POST"])
@login_required
def upload_dataset():

    if "dataset" not in request.files:
        return jsonify({
            "success": False,
            "message": "No dataset was provided."
        }), 400

    file = request.files["dataset"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "message": "Please select a file."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "message": "Only CSV, XLSX and XLS files are supported."
        }), 400

    original_name = secure_filename(file.filename)

    if not original_name:
        return jsonify({
            "success": False,
            "message": "Invalid filename."
        }), 400

    unique_name = f"{uuid.uuid4().hex}_{original_name}"

    file_path = Path(app.config["UPLOAD_FOLDER"]) / unique_name

    try:
        file.save(file_path)

        df = load_dataset(file_path)

        profile = generate_basic_profile(df)

        # Save this dataset in the logged-in user's history
        save_dataset_record(
            user_id=session["user_id"],
            dataset_id=unique_name,
            original_filename=original_name,
            total_rows=len(df),
            total_columns=len(df.columns)
        )

        return jsonify({
            "success": True,
            "message": "Dataset uploaded successfully.",
            "filename": original_name,
            "dataset_id": unique_name,
            "dataset_url": url_for(
                "dataset_page",
                dataset_id=unique_name
            ),
            "profile": profile
        })

    except Exception:

        if file_path.exists():
            file_path.unlink()

        app.logger.exception("Dataset upload failed.")

        return jsonify({
            "success": False,
            "message": "Unable to process the uploaded dataset."
        }), 400

# --------------------------------------------------
# FILE SIZE ERROR
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "message": "File size exceeds the 50 MB limit."
    }), 413


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )
