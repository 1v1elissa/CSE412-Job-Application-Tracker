import psycopg
from flask import render_template, request, redirect, url_for
from psycopg import cursor
from app.database.database import get_db_connection


def register_position_routes(app):

    @app.route("/positions", methods=["GET", "POST"])
    def positions():
        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            if request.method == "POST":
                company_id = request.form.get("company_id", "")
                job_title = request.form.get("job_title", "").strip()
                salary = request.form.get("salary", "").strip() or None
                job_type = request.form.get("job_type", "").strip() or None
                location = request.form.get("location", "").strip() or None
                work_mode = request.form.get("work_mode", "").strip() or None
                deadline = request.form.get("deadline", "").strip() or None
                posting_url = request.form.get("posting_url", "").strip() or None

                if not company_id or not job_title:
                    error = "Company and job title are required."
                else:
                    cursor.execute("""
                        INSERT INTO position
                            (company_id, job_title, salary, job_type, location,
                             work_mode, deadline, posting_url, date_posted)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
                    """, (company_id, job_title, salary, job_type, location,
                          work_mode, deadline, posting_url))
                    connection.commit()
                    return redirect(url_for("positions"))
            # Search bar: search open positions from dashboard
            keyword = request.args.get("keyword", "").strip()
            company = request.args.get("company", "").strip()
            job_type = request.args.get("job_type", "").strip()
            work_mode = request.args.get("work_mode", "").strip()
            location = request.args.get("location", "").strip()

            conditions = []
            params = []

            if keyword:
                conditions.append("(p.job_title ILIKE %s OR c.company_name ILIKE %s)")
                params += [f"%{keyword}%", f"%{keyword}%"]
            if company:
                conditions.append("p.company_id = %s")
                params.append(company)
            if job_type:
                conditions.append("p.job_type = %s")
                params.append(job_type)
            if work_mode:
                conditions.append("p.work_mode = %s")
                params.append(work_mode)
            if location:
                conditions.append("p.location ILIKE %s")
                params.append(f"%{location}%")

            where_clause = ""
            if conditions:
                where_clause = "WHERE " + " AND ".join(conditions)

            cursor.execute(f"""
                SELECT
                    p.position_id,
                    c.company_name,
                    p.job_title,
                    p.job_type,
                    p.work_mode,
                    p.location,
                    p.salary,
                    p.deadline
                FROM position p
                JOIN company c
                    ON p.company_id = c.company_id
                {where_clause}
                ORDER BY p.date_posted DESC, p.position_id DESC
            """, params)
            position_list = cursor.fetchall()
            is_search = len(conditions) > 0

            cursor.execute("SELECT company_id, company_name FROM company ORDER BY company_name")
            company_list = cursor.fetchall()
            cursor.close()

        finally:
            connection.close()

        return render_template(
            "positions.html",
            positions=position_list,
            is_search=is_search,
            companies=company_list,
            error=error,
            form=request.form,
            message=request.args.get("message")
        )

    @app.route("/positions/<int:position_id>/delete", methods=["POST"])
    def delete_position(position_id):
        connection = get_db_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM position_skill WHERE position_id = %s", (position_id,))
            cursor.execute("DELETE FROM position WHERE position_id = %s", (position_id,))
            connection.commit()
            message = "Position deleted."

        except psycopg.errors.ForeignKeyViolation:
            connection.rollback()
            message = "This position can't be deleted because applications are linked to it."

        finally:
            connection.close()

        return redirect(url_for("positions", message=message))

    @app.route("/positions/<int:position_id>/edit", methods=["GET", "POST"])
    def edit_position(position_id):
        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()
            if request.method == "POST":
                company_id = request.form.get("company_id")
                job_title = request.form.get("job_title")
                salary = request.form.get("salary")
                job_type = request.form.get("job_type")
                location = request.form.get("location")
                work_mode = request.form.get("work_mode")
                deadline = request.form.get("deadline")
                posting_url = request.form.get("posting_url")

                if not company_id or not job_title:
                    error = "Company and job title are required."
                else:
                    cursor.execute("""
                        UPDATE position
                        SET company_id = %s,
                            job_title = %s,
                            salary = %s,
                            job_type = %s,
                            location = %s,
                            work_mode = %s,
                            deadline = %s,
                            posting_url = %s
                        WHERE position_id = %s
                    """, (company_id, job_title, salary, job_type, location,
                          work_mode, deadline, posting_url, position_id))
                    connection.commit()
                    return redirect(url_for("positions"))

            cursor.execute("""
                SELECT position_id, company_id, job_title, salary, job_type,
                       location, work_mode, deadline, posting_url
                FROM position
                WHERE position_id = %s
            """, (position_id,))
            position = cursor.fetchone()

            cursor.execute("SELECT company_id, company_name FROM company ORDER BY company_name")
            company_list = cursor.fetchall()
            cursor.close()
            
        finally:
            connection.close()

        if position is None:
            return redirect(url_for("positions", message="That position doesn't exist."))

        return render_template(
            "edit_position.html",
            position=position,
            companies=company_list,
            error=error,
        )