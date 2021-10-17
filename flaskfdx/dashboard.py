import functools

from flask import(
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from werkzeug.exceptions import abort

from flaskfdx.auth import login_required
from flaskfdx.db import get_db

bp = Blueprint('dashboard', __name__)

@bp.route('/')
def index():
    db = get_db()
    fourweeks = db.execute(
            'SELECT * FROM totals ORDER BY date DESC LIMIT 56'
            ).fetchall()
    lastseven = {}
    for row in fourweeks:
        if row['date'] not in lastseven:
            lastseven[row['date']] = {}
        if row['entity'] == 'contract':
            stops = row['delstops'] + row['pustops']
            pkgs = row['delpkgs'] + row['pupkgs']
            lastseven[row['date']]['stops'] = stops
            lastseven[row['date']]['pkgs'] = pkgs
            lastseven[row['date']]['pkgsperstop'] = round(pkgs / stops, 2)
        if row['entity'] == 'terminal' :
            lastseven[row['date']]['termpkgs'] = row['prepkgs']
            lastseven[row['date']]['percenttermvol'] = round(100 * stops / row['prepkgs'], 2)

    return render_template('dashboard/index.html', lastseven=lastseven)
