from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from .models import Note
from . import db

views = Blueprint('views', __name__)

@views.route('/', methods=['GET', 'POST'])
@login_required
def home():
    if request.method == 'POST':
        if 'note' in request.form:  # Adding a note
            note = request.form.get('note', '').strip()
            if len(note) < 1:
                flash('Note is too short!', category='error')
            else:
                new_note = Note(data=note, user_id=current_user.id)
                db.session.add(new_note)
                db.session.commit()
                flash('Note added', category='success')
        elif 'delete_note_id' in request.form:  # Deleting a note
            note_id = request.form.get('delete_note_id')
            note = Note.query.get(int(note_id))
            if note and note.user_id == current_user.id:
                db.session.delete(note)
                db.session.commit()
                flash('Note deleted', category='success')
            else:
                flash("Could not delete note.", category="error")

    return render_template("home.html", user=current_user)
