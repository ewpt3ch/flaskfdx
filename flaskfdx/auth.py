import functools

from flask import(
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

from flaskfdx.db import get_db

bp = Blueprint('auth', __name__, url_prefix='/auth')

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))

        return view(**kwargs)

    return wrapped_view

@bp.route('/register', methods=('GET', 'POST'))
@login_required
def register():
    if request.method == 'POST':
        userid = request.form['userid']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        error = None

        if not userid:
            error = 'Userid is required.'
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
                return redirect(url_for("index"))

        flash(error)

    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        userid = request.form['userid']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute(
                'SELECT * FROM users WHERE userid =?', (userid,)
        ).fetchone()

        if user is None:
            error = 'Userid or Password incorrect.'
        elif not check_password_hash(user['password'], password):
            error = 'Userid or Password incorrect.'

        if error is None:
            session.clear()
            session['user_id'] = user['userid']
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute(
            'SELECT * FROM users WHERE userid = ?', (user_id,)
        ).fetchone()

@bp.route('.logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


