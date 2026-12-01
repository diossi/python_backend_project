from flask import Blueprint, redirect, render_template
from flask_login import current_user, login_required, login_user, logout_user

from data import db_session
from data.users import User
from forms.forms import LoginForm, RegisterForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Регистрация нового пользователя."""
    form = RegisterForm()
    if form.validate_on_submit():
        if form.password.data != form.password_again.data:
            return render_template(
                "register.html",
                title="Регистрация",
                form=form,
                message="Пароли не совпадают",
                current_user=current_user,
            )

        with db_session.session_scope() as db_sess:
            if db_sess.query(User).filter(User.email == form.email.data).first():
                return render_template(
                    "register.html",
                    title="Регистрация",
                    form=form,
                    message="Такой пользователь уже есть",
                    current_user=current_user,
                )

            user_invite = form.user_invite.data if form.is_invite.data else 0
            user = User(
                email=form.email.data,
                gender=form.gender.data,
                user_invite=user_invite,
                is_invite=bool(form.is_invite.data),
            )
            user.set_password(form.password.data)
            db_sess.add(user)
            db_sess.commit()
        return redirect("/login")

    return render_template(
        "register.html",
        title="Регистрация",
        form=form,
        current_user=current_user,
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Аутентификация пользователя."""
    form = LoginForm()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember_me.data)
                return redirect("/")

        return render_template(
            "login.html",
            title="Логин",
            message="Неправильный логин или пароль",
            form=form,
            current_user=current_user,
        )

    return render_template("login.html", title="Логин", form=form, current_user=current_user)


@auth_bp.route("/logout")
@login_required
def logout():
    """Выход из учётной записи."""
    logout_user()
    return redirect("/")
