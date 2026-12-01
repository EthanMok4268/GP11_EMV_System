"""Voter participation and ballot routes."""
import sqlite3

from flask import Blueprint, flash, redirect, request, session, url_for

from . import db as database, translate
from .auth import login_required
from .db import get_db
from .services import get_election_status, record_vote

bp = Blueprint("voting", __name__)


# -------------------------------------------------------------------------
# ROUTES: VOTER ACTIONS (REQUEST ELIGIBILITY & ATOMIC VOTING)
# -------------------------------------------------------------------------
@bp.route("/election/<int:election_id>/request", methods=["POST"])
@login_required
def request_participation(election_id):
    try:
        with get_db() as db:
            db.execute("BEGIN IMMEDIATE")
            election = database.find_election(election_id)
            if not election:
                flash(translate("voting_election_not_found"), "danger")
                return redirect(url_for("elections.dashboard"))
            status = get_election_status(election)
            if session.get("role") != "VOTER" or status == "DRAFT":
                flash(translate("voting_not_available"), "danger")
                return redirect(url_for("elections.dashboard"))
            if status not in ("UPCOMING", "ACTIVE"):
                flash(translate("voting_requests_closed"), "danger")
                return redirect(url_for("elections.view_election", election_id=election_id))
            database.create_participation(election_id, session["user_id"])
        flash(translate("voting_request_submitted"), "success")
    except sqlite3.IntegrityError:
        flash(translate("voting_duplicate_request"), "warning")
    return redirect(url_for("elections.view_election", election_id=election_id))


# -------------------------------------------------------------------------
# ROUTES: CAST A BALLOT
# -------------------------------------------------------------------------
@bp.route("/election/<int:election_id>/vote", methods=["POST"])
@login_required
def cast_vote(election_id):
    message, category = record_vote(
        election_id, session["user_id"], request.form.get("candidate_id"), session.get("role")
    )
    flash(message, category)
    return redirect(url_for("elections.view_election", election_id=election_id))