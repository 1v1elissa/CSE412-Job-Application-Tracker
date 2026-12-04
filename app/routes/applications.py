import psycopg
from flask import redirect, render_template, request, url_for, session
from app.database.database import get_db_connection

STATUSES = ["Applied", "Under Review", "Interviewing", "Offer", "Rejected", "Withdrawn"]


def register_application_routes(app):

    def render_list(error=None):
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))

        with get_db_connection() as conn:
            applications = conn.execute("""
                SELECT a.application_id, c.company_name, p.job_title, a.date_applied,
                       a.resume_version, a.notes,
                       (SELECT su.status_label FROM status_update su
                        WHERE su.application_id = a.application_id
                        ORDER BY su.updated_at DESC LIMIT 1)
                FROM application a
                JOIN position p ON a.position_id = p.position_id
                JOIN company c ON p.company_id = c.company_id
                WHERE a.user_id = %s
                ORDER BY a.date_applied DESC
            """, (user_id,)).fetchall()

            positions = conn.execute("""
                SELECT p.position_id, c.company_name, p.job_title
                FROM position p JOIN company c ON p.company_id = c.company_id
                ORDER BY c.company_name, p.job_title
            """).fetchall()

        return render_template("applications.html", applications=applications,
                               positions=positions, statuses=STATUSES, error=error)

    @app.route("/applications")
    def applications():
        return render_list()

    @app.route("/applications/new", methods=["POST"])
    def application_create():
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))
        
        f = request.form
        try:
            with get_db_connection() as conn:
                app_id = conn.execute("""
                    INSERT INTO application (user_id, position_id, date_applied, resume_version, notes)
                    VALUES (%s, %s, %s, %s, %s) RETURNING application_id
                """, (user_id, f["position_id"], f["date_applied"],
                      f.get("resume_version") or None, f.get("notes") or None)).fetchone()[0]
                conn.execute("""
                    INSERT INTO status_update (application_id, status_label)
                    VALUES (%s, 'Applied')
                """, (app_id,))
        except psycopg.errors.UniqueViolation:
            return render_list("You already applied to that position."), 400
        return redirect(url_for("applications"))

    @app.route("/applications/<int:application_id>/edit", methods=["POST"])
    def application_edit(application_id):
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))

        f = request.form
        with get_db_connection() as conn:
            conn.execute("""
                UPDATE application SET resume_version = %s, notes = %s
                WHERE application_id = %s AND user_id = %s
            """, (f.get("resume_version") or None, f.get("notes") or None,
                  application_id, user_id))
        return redirect(url_for("applications"))

    @app.route("/applications/<int:application_id>/status", methods=["POST"])
    def application_status(application_id):
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))

        status = request.form.get("status_label")
        if status not in STATUSES:
            return render_list("Unknown status."), 400
        # Status is history: insert a new row, never update the old ones.
        # The user_id check keeps one user from changing another's application.
        with get_db_connection() as conn:
            conn.execute("""
                INSERT INTO status_update (application_id, status_label, note)
                SELECT application_id, %s, %s FROM application
                WHERE application_id = %s AND user_id = %s
            """, (status, request.form.get("note") or None, application_id, user_id))
        return redirect(url_for("applications"))

    @app.route("/applications/<int:application_id>/delete", methods=["POST"])
    def application_delete(application_id):
        # status_update, interview and application_contact cascade in the schema
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))

        with get_db_connection() as conn:
            conn.execute("DELETE FROM application WHERE application_id = %s AND user_id = %s",
                         (application_id, user_id))
        return redirect(url_for("applications"))
