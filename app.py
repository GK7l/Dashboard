from flask import Flask, render_template, request, redirect, session, send_file
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from io import BytesIO
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey123"

# ================= GOOGLE SHEETS ================= #

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
client = gspread.authorize(creds)
SHEET_ID = "1RqzWe2MvPx2LH71YtCWay4I0Jritgtu86IU92_YgAWo"


def _open_ws(name):
    try:
        return client.open_by_key(SHEET_ID).worksheet(name)
    except Exception as e:
        print(f"[SHEETS] cannot open '{name}': {e}")
        return None


def attendance_sheet():
    return _open_ws("Employee data")


def users_sheet():
    return _open_ws("User_details")


def production_sheet():
    return _open_ws("Employee data")


# ================= HELPERS ================= #

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    try:
        df = pd.DataFrame(users_sheet().get_all_records())
        df.columns = df.columns.str.strip()
        if "User id" not in df.columns:
            return None
        row = df[df["User id"].astype(str).str.strip() == str(user_id).strip()]
        if row.empty:
            return None
        return row.iloc[0].to_dict()
    except Exception as e:
        print(f"get_current_user error: {e}")
        return None


def login_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/")
        return f(*args, **kwargs)

    return decorated


def get_attendance():
    ws = attendance_sheet()
    if ws is None:
        return pd.DataFrame()
    try:
        df = pd.DataFrame(ws.get_all_records())
        df.columns = df.columns.str.strip()
        if "Attendance" in df.columns:
            mapping = {
                "P": "Present",
                "A": "Absent",
                "L": "Leave",
                "HD": "Half Day",
                "WO": "Work From Office",
            }
            df["Attendance"] = (
                df["Attendance"]
                .astype(str)
                .str.strip()
                .map(mapping)
                .fillna(df["Attendance"])
            )
        if "Date" in df.columns:
            year = datetime.now().year
            df["Date"] = df["Date"].astype(str) + f"-{year}"
            df["Date"] = pd.to_datetime(
                df["Date"], format="%d-%b-%Y", errors="coerce"
            )
        return df
    except Exception as e:
        print(f"get_attendance error: {e}")
        return pd.DataFrame()


def _apply_visibility_filter(df):
    role = session.get("role", "user").lower()
    if role in ("om", "lead"):
        return df

    if role == "sme":
        uname = session.get("username", "").strip()
        team = session.get("team", "").strip()

        cond = pd.Series(False, index=df.index)
        if team and "Team" in df.columns:
            cond |= df["Team"].astype(str).str.strip() == team
        if uname and "SME" in df.columns:
            cond |= df["SME"].astype(str).str.strip() == uname

        if not cond.any():
            try:
                udf = pd.DataFrame(users_sheet().get_all_records())
                udf.columns = udf.columns.str.strip()
                team_ids = (
                    udf[udf["SME"].astype(str).str.strip() == uname]
                    .get("Usernames", [])
                    .astype(str)
                    .str.strip()
                    .tolist()
                )
                if uname and uname not in team_ids:
                    team_ids.append(uname)
                if "Employee User ID" in df.columns:
                    cond |= df["Employee User ID"].astype(str).str.strip().isin(team_ids)
            except Exception as e:
                print(f"[SME FILTER] lookup failed: {e}")

        if uname and "Employee User ID" in df.columns:
            cond |= df["Employee User ID"].astype(str).str.strip() == uname
        if session.get("user_id") and "User id" in df.columns:
            cond |= df["User id"].astype(str).str.strip() == session["user_id"]

        return df[cond].drop_duplicates()

    uname = session.get("username") or session.get("user_id", "")
    if "Employee User ID" in df.columns:
        return df[df["Employee User ID"].astype(str).str.strip() == uname]
    return df


# ================= ROUTES ================= #

@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    debug_ids = []
    try:
        ws = users_sheet()
        if ws is not None:
            df_sample = pd.DataFrame(ws.get_all_records())
            df_sample.columns = df_sample.columns.str.strip()
            if "User id" in df_sample.columns:
                debug_ids = df_sample["User id"].astype(str).str.strip().head(10).tolist()
    except Exception as e:
        print(f"[LOGIN] sample ids failed: {e}")

    if request.method == "POST":
        user_id = request.form.get("user_id", "").strip()
        try:
            df = pd.DataFrame(users_sheet().get_all_records())
            df.columns = df.columns.str.strip()
            if "User id" not in df.columns:
                error = "DB error"
            else:
                row = df[df["User id"].astype(str).str.strip() == user_id]
                if row.empty:
                    error = "User ID not found"
                else:
                    user = row.iloc[0].to_dict()
                    session["user_id"] = user_id
                    session["name"] = user.get("Name", user_id)
                    session["role"] = user.get("Role", "user").strip().lower()
                    session["team"] = user.get("Team", "").strip()
                    session["username"] = user.get("Usernames", "").strip()
                    session["full_name"] = user.get("Name", "").strip()
                    role = session["role"]
                    if role == "om":
                        return redirect("/dashboard_om")
                    elif role == "lead":
                        return redirect("/dashboard_lead")
                    elif role == "sme":
                        return redirect("/dashboard_sme")
                    elif role == "team":
                        return redirect("/dashboard_team")
                    else:
                        return redirect("/dashboard_user")
        except Exception as e:
            error = str(e)
            print(f"[LOGIN] exc {e}")
    return render_template("login.html", error=error, debug_ids=debug_ids)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/debug")
def debug():
    results = {}
    for name, fn in (
        ("attendance", attendance_sheet),
        ("users", users_sheet),
        ("production", production_sheet),
    ):
        try:
            raw = fn().get_all_records()
            df = pd.DataFrame(raw)
            results[name] = {
                "status": "OK",
                "records": len(df),
                "columns": list(df.columns),
                "sample": df.head(1).to_dict(orient="records"),
            }
        except Exception as e:
            results[name] = {"status": "ERROR", "error": str(e)}
    return results


@app.route("/totals")
@login_required
def totals():
    df = get_attendance()
    df = _apply_visibility_filter(df)
    return df["Attendance"].value_counts().to_dict() if "Attendance" in df.columns else {}


@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    df = get_attendance()
    df = _apply_visibility_filter(df)

    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")
    if start_date and end_date:
        st = pd.to_datetime(start_date)
        en = pd.to_datetime(end_date)
        df = df[(df["Date"] >= st) & (df["Date"] <= en)]
    else:
        st = en = ""

    total_summary = df["Attendance"].value_counts().to_dict() if "Attendance" in df.columns else {}
    if "Employee User ID" in df.columns and "Attendance" in df.columns:
        pivot = pd.pivot_table(
            df,
            index="Employee User ID",
            columns="Attendance",
            aggfunc="size",
            fill_value=0,
        ).reset_index()
        for col in [
            "Present",
            "Absent",
            "Leave",
            "Half Day",
            "Work From Office",
        ]:
            if col not in pivot.columns:
                pivot[col] = 0
        pivot["Total Days"] = (
            pivot.get("Present", 0)
            + pivot.get("Absent", 0)
            + pivot.get("Leave", 0)
            + pivot.get("Half Day", 0)
            + pivot.get("Work From Office", 0)
        )
        absent_leave_table = pivot[["Employee User ID", "Absent", "Leave"]]
        full_summary_data = pivot.to_dict(orient="records")
        absent_leave_data = absent_leave_table.to_dict(orient="records")
    else:
        full_summary_data = []
        absent_leave_data = []

    if "Date" in df.columns:
        df["Date"] = df["Date"].dt.strftime("%d-%m-%Y")

    role = session.get("role", "user")
    back_map = {
        "om": "/dashboard_om",
        "lead": "/dashboard_lead",
        "sme": "/dashboard_sme",
        "team": "/dashboard_team",
        "user": "/dashboard_user",
    }
    back_url = back_map.get(role, "/dashboard_user")

    return render_template(
        "attendance.html",
        present_total=total_summary.get("Present", 0),
        absent_total=total_summary.get("Absent", 0),
        leave_total=total_summary.get("Leave", 0),
        halfday_total=total_summary.get("Half Day", 0),
        absent_leave=absent_leave_data,
        full_summary=full_summary_data,
        start_date=st.strftime("%Y-%m-%d") if st else "",
        end_date=en.strftime("%Y-%m-%d") if en else "",
        name=session.get("name"),
        role=role,
        back_url=back_url,
    )


@app.route("/production")
@login_required
def production():
    role = session.get("role", "user")
    df = pd.DataFrame(production_sheet().get_all_records())
    df.columns = df.columns.str.strip()

    if role not in ("om", "lead"):
        if role == "sme":
            df = _apply_visibility_filter(df)
        else:
            uname = session.get("username", "").strip()
            if uname and "Employee User ID" in df.columns:
                df = df[
                    df["Employee User ID"].astype(str).str.strip() == uname
                ]
            else:
                df = pd.DataFrame()

    tasks = sorted(df.get("Task type", pd.Series()).dropna().astype(str).str.strip().unique())
    sel = request.args.get("task", "").strip().lower()
    if sel:
        df = df[
            df["Task type"].astype(str).str.strip().str.lower() == sel
        ]

    delivered_col = None
    if sel == "making":
        delivered_col = "Making Jobs Delivered"
    elif sel == "editing":
        delivered_col = "Editing Jobs Delivered"
    elif sel == "training":
        delivered_col = "Training Jobs Delivered"

    if delivered_col and delivered_col in df.columns:
        summary = (
            df.groupby("Employee User ID")[delivered_col]
              .sum()
              .reset_index(name="Total Production")
        )
    else:
        summary = (
            df.groupby("Employee User ID")
              .size()
              .reset_index(name="Total Production")
        )

    return render_template(
        "production.html",
        data=summary.to_dict(orient="records"),
        name=session.get("name"),
        role=role,
        tasks=tasks,
        selected_task=sel,
    )


@app.route("/users_details")
@login_required
def users_details():
    df = pd.DataFrame(users_sheet().get_all_records())
    df.columns = df.columns.str.strip()
    role = session.get("role", "user")
    back_url = f"/dashboard_{role}"

    if role == "user":
        df = df[df["User id"].astype(str).str.strip() == session["user_id"]]
    elif role == "sme":
        uname = session.get("username", "").strip()
        team = session.get("team", "").strip()

        cond = pd.Series(False, index=df.index)
        if team and "Team" in df.columns:
            cond |= df["Team"].astype(str).str.strip() == team
        if uname and "SME" in df.columns:
            cond |= df["SME"].astype(str).str.strip() == uname

        selfrow = df[df["User id"].astype(str).str.strip() == session["user_id"]]
        df = pd.concat([df[cond], selfrow]).drop_duplicates()

        keep = ["User id", "Name", "Usernames", "SME", "Role", "Profile image"]
        df = df[[c for c in keep if c in df.columns]]

    return render_template(
        "users_details.html",
        data=df.to_dict(orient="records"),
        name=session.get("name"),
        role=role,
        back_url=back_url,
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = get_current_user()
    if not user:
        return redirect("/")
    if request.method == "POST":
        new_name = request.form.get("name", "").strip()
        session["name"] = new_name
        try:
            df = pd.DataFrame(users_sheet().get_all_records())
            df.columns = df.columns.str.strip()
            idx = df[df["User id"].astype(str).str.strip() == session["user_id"]].index
            if not idx.empty:
                r = idx[0] + 2
                c = df.columns.get_loc("Name") + 1
                users_sheet().update_cell(r, c, new_name)
        except Exception as e:
            print(f"profile update {e}")
        return redirect("/profile")
    email = user.get("Email", user.get("Usernames", ""))
    photo = user.get("Photo", user.get("Profile image", ""))
    return render_template(
        "profile.html",
        name=user.get("Name", ""),
        email=email,
        role=user.get("Role", ""),
        photo=photo,
    )


@app.route("/download")
@login_required
def download():
    df = get_attendance()
    pivot = pd.pivot_table(
        df,
        index="Employee User ID",
        columns="Attendance",
        aggfunc="size",
        fill_value=0,
    ).reset_index()
    output = BytesIO()
    pivot.to_excel(output, index=False)
    output.seek(0)
    return send_file(
        output,
        download_name="attendance_summary.xlsx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/download/users")
@login_required
def download_users():
    df = pd.DataFrame(users_sheet().get_all_records())
    output = BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    return send_file(
        output,
        download_name="users_details.xlsx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/ping")
def ping():
    return "pong", 200


@app.route("/dashboard_om")
@login_required
def dashboard_om():
    return render_template("dashboard_om.html", name=session.get("name"))


@app.route("/dashboard_lead")
@login_required
def dashboard_lead():
    return render_template("dashboard_lead.html", name=session.get("name"))


@app.route("/dashboard_sme")
@login_required
def dashboard_sme():
    return render_template("dashboard_sme.html", name=session.get("name"))


@app.route("/dashboard_team")
@login_required
def dashboard_team():
    return render_template("dashboard_team.html", name=session.get("name"))


@app.route("/dashboard_user")
@login_required
def dashboard_user():
    name = session.get("name")
    df_att = _apply_visibility_filter(get_attendance())
    att_totals = df_att["Attendance"].value_counts().to_dict() if "Attendance" in df_att.columns else {}
    df_prod = pd.DataFrame(production_sheet().get_all_records())
    df_prod.columns = df_prod.columns.str.strip()
    uname = session.get("username", "").strip()
    if uname and "Employee User ID" in df_prod.columns:
        df_prod = df_prod[df_prod["Employee User ID"].astype(str).str.strip() == uname]
    prod_count = len(df_prod)
    return render_template(
        "dashboard_user.html",
        name=name,
        attendance_totals=att_totals,
        production_count=prod_count,
    )


if __name__ == "__main__":
    print("Registered routes:")
    for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
        print(f"{rule.rule} -> {','.join(sorted(rule.methods))}")
    print("Starting Flask server on 127.0.0.1:5000")
    app.run(debug=False, host="127.0.0.1", port=5000)