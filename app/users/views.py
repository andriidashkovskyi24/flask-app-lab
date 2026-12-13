from flask import render_template, request, redirect, url_for, flash, make_response
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import select
from app import db
from app.users import users_bp
from app.users.models import User
from app.users.forms import RegistrationForm


@users_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('users.profile'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Реєстрація пройшла успішно! Тепер увійдіть у систему.', 'success')
        return redirect(url_for('users.login'))

    return render_template('users/register.html', form=form)


@users_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('users.profile'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Успішний вхід!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('users.profile'))
        else:
            flash('Wrong data! Try again!', 'danger')
            return redirect(url_for('users.login'))

    return render_template('users/login.html')


@users_bp.route('/profile')
@login_required
def profile():
    cookies = request.cookies
    theme = request.cookies.get('theme', 'light')
    return render_template(
        'users/profile.html',
        username=current_user.username,
        user=current_user,
        cookies=cookies,
        theme=theme,
    )


@users_bp.route('/users')
@login_required
def users_list():
    users = db.session.scalars(select(User).order_by(User.id.asc())).all()
    return render_template('users/users_list.html', title='Users List', users=users)


@users_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Ви вийшли із системи.', 'info')
    return redirect(url_for('users.login'))


@users_bp.route('/profile/set_cookie', methods=['POST'])
@login_required
def set_cookie():
    key = request.form.get('cookie_name')
    value = request.form.get('cookie_value')
    max_age = request.form.get('cookie_age', type=int)

    response = make_response(redirect(url_for('users.profile')))
    if key and value:
        response.set_cookie(key, value, max_age=max_age)
        flash(f'Кукі "{key}" успішно додано!', 'success')
    else:
        flash('Будь ласка, заповніть ключ та значення кукі!', 'danger')
    return response


@users_bp.route('/profile/delete_cookie', methods=['POST'])
@login_required
def delete_cookie():
    key = request.form.get('cookie_name')
    response = make_response(redirect(url_for('users.profile')))
    if key:
        response.set_cookie(key, '', expires=0)
        flash(f'Кукі "{key}" успішно видалено!', 'info')
    return response


@users_bp.route('/profile/clear_cookies')
@login_required
def clear_cookies():
    response = make_response(redirect(url_for('users.profile')))
    for cookie_key in request.cookies:
        response.set_cookie(cookie_key, '', expires=0)
    flash('Всі кукі успішно видалено!', 'warning')
    return response


@users_bp.route('/profile/change_theme/<theme_name>')
@login_required
def change_theme(theme_name):
    response = make_response(redirect(url_for('users.profile')))
    response.set_cookie('theme', theme_name, max_age=60 * 60 * 24 * 30)
    flash(f'Колірну схему змінено на: {theme_name}', 'success')
    return response