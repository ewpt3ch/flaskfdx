import functools

from flask import(
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

from flaskfdx.db import get_db

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        userid = request.form['username']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        error = None

        if not userid:
            error = 'Username if required.'
        elif not email:
            error = 'Email is required.'
        elif not password:
            error = 'Password is required.'

        if error is None:
            try:
                db.execute(
                    "INSERT INTO users (userid, email, password) VALUES (?, ?, ?)",
                    (userid, email, generate_password_hash(password)),
                )
                db.commit()
            except db.IntegrityError:
                error = f"User {userid} is already registered."
            else:
                return redirect(url_for("auth.login"))

        flash(error)

    return render_template('auth/register.html')
