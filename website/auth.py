from flask import Blueprint, render_template, request, flash, redirect, url_for
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from flask_login import login_user, login_required, logout_user, current_user
from flask_login import current_user

auth = Blueprint('auth', __name__)


@auth.route('/home')
def home():
    return render_template("home.html", user=current_user)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email') or ''
        password = request.form.get('password') or ''

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            flash('Logged in successfully!', category='success')
            login_user(user, remember=True)
            return redirect(url_for('views.home'))
        elif user:
            flash('Incorrect password, try again.', category='error')
        else:
            flash('Email does not exist.', category='error')

        # Preserve entered email on error
        return render_template("login.html", user=current_user, email=email)

    # GET request
    return render_template("login.html", user=current_user)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        # Get form values and trim whitespace
        email = request.form.get('email', '').strip()
        first_name = request.form.get('firstName', '').strip()
        password1 = request.form.get('password1', '')
        password2 = request.form.get('password2', '')

        # Validation with specific flash messages
        if User.query.filter_by(email=email).first():
            flash("Email already exists. Please use another.", "error")
            return render_template("sign_up.html", user=current_user, email=email, first_name=first_name)

        if len(email) < 9:
            flash("Email must be at least 9 characters long.", "error")
            return render_template("sign_up.html", user=current_user, email=email, first_name=first_name)

        if len(first_name) < 4:
            flash("First name must be at least 4 characters long.", "error")
            return render_template("sign_up.html", user=current_user, email=email, first_name=first_name)

        if password1 != password2:
            flash("Passwords do not match.", "error")
            return render_template("sign_up.html", user=current_user, email=email, first_name=first_name)

        if len(password1) < 7:
            flash("Password must be at least 7 characters long.", "error")
            return render_template("sign_up.html", user=current_user, email=email, first_name=first_name)

        # All validations passed, create new user
        new_user = User(
            email=email,
            first_name=first_name,
            password=generate_password_hash(password1)
        )
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user, remember=True)
        flash(f"Account created! Welcome {first_name}!", "success")
        return redirect(url_for('views.home'))

    # GET request
    return render_template("sign_up.html", user=current_user)
