from flask import Blueprint, redirect, render_template
from flask_login import current_user, login_required

from data import db_session
from data.items import Item
from data.users import User
from forms.forms import (
    BalanceIn,
    BalanceOut,
    ChangeGender,
    ChangeLogin,
    ChangePassword,
    ChangeProductInterest,
    ChangeSity,
)

account_bp = Blueprint("account", __name__)


@account_bp.route("/personal_account", methods=["GET", "POST"])
@login_required
def personal_account():
    """Личный кабинет: корзина и история покупок."""
    with db_session.session_scope() as db_sess:
        want_buy_list = current_user.want_buy_list[:]
        buy_list = current_user.buy_list
        for cart_item in want_buy_list:
            item = db_sess.get(Item, cart_item.id_original_item)
            if item:
                cart_item.name = item.name
                cart_item.price = item.price - item.price_down
            else:
                current_user.want_buy_list.remove(cart_item)
                db_sess.merge(current_user)
                db_sess.commit()
                return redirect("/personal_account")

        return render_template(
            "personal_account.html",
            title="Личный кабинет",
            current_user=current_user,
            want_buy_list=want_buy_list,
            buy_list=buy_list,
        )


@account_bp.route("/change_login", methods=["GET", "POST"])
@login_required
def change_login():
    """Смена логина пользователя."""
    form = ChangeLogin()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            if db_sess.query(User).filter(User.login == form.login.data).first():
                return render_template(
                    "change_login.html",
                    title="Смена логина",
                    form=form,
                    message="Такой логин уже занят",
                    current_user=current_user,
                )
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            user.login = form.login.data
            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "change_login.html",
        title="Смена логина",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    """Смена пароля пользователя."""
    form = ChangePassword()
    if form.validate_on_submit():
        if form.new_password.data != form.new_password_again.data:
            return render_template(
                "change_password.html",
                title="Смена пароля",
                form=form,
                message="Пароли не совпадают",
                current_user=current_user,
            )

        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            if user and user.check_password(form.current_password.data):
                user.set_password(form.new_password.data)
                db_sess.commit()
                return redirect("/personal_account")

        return render_template(
            "change_password.html",
            title="Смена пароля",
            form=form,
            message="Неправильный пароль",
            current_user=current_user,
        )

    return render_template(
        "change_password.html",
        title="Смена пароля",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/change_sity", methods=["GET", "POST"])
@login_required
def change_sity():
    """Смена города пользователя."""
    form = ChangeSity()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            user.sity = form.sity.data
            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "change_sity.html",
        title="Смена города",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/change_gender", methods=["GET", "POST"])
@login_required
def change_gender():
    """Смена пола пользователя."""
    form = ChangeGender()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            user.gender = form.gender.data
            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "change_gender.html",
        title="Смена пола",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/change_product_interest", methods=["GET", "POST"])
@login_required
def change_product_interest():
    """Смена интересующей категории товаров."""
    form = ChangeProductInterest()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            user.the_product_of_interest = form.product_interest.data
            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "change_product_interest.html",
        title="Интересы",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/balance_in", methods=["GET", "POST"])
@login_required
def balance_in():
    """Пополнение баланса (с учётом бонуса и реферальной программы)."""
    form = BalanceIn()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            money = int(form.money.data)
            user.balance = int(user.balance) + money
            user.all_balance_in = int(user.all_balance_in) + money

            if user.is_bonus:
                user.balance = int(user.balance) + 500
                user.all_balance_in = int(user.all_balance_in) + 500
                user.is_bonus = False

            if user.is_invite:
                invite_user = db_sess.get(User, current_user.user_invite)
                if invite_user:
                    bonus = int(money * 0.1)
                    invite_user.balance = int(invite_user.balance) + bonus
                    invite_user.all_balance_in = int(invite_user.all_balance_in) + bonus

            if money >= 5000:
                user.is_bonus = True

            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "balance_in.html",
        title="Пополнение",
        form=form,
        current_user=current_user,
    )


@account_bp.route("/balance_out", methods=["GET", "POST"])
@login_required
def balance_out():
    """Вывод средств с баланса."""
    form = BalanceOut()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            user = db_sess.query(User).filter(User.email == current_user.email).first()
            money = int(form.money.data)
            if money > int(user.balance):
                return render_template(
                    "balance_out.html",
                    title="Вывод",
                    form=form,
                    message="Нельзя вывести больше, чем у вас есть",
                    current_user=current_user,
                )
            user.balance = int(user.balance) - money
            user.all_balance_out = int(user.all_balance_out) + int(money * 0.8)
            db_sess.commit()
        return redirect("/personal_account")

    return render_template(
        "balance_out.html",
        title="Вывод",
        form=form,
        current_user=current_user,
    )
