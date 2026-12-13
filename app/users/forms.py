from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.users.models import User


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Введіть ім'я користувача."),
            Length(min=3, max=80, message="Логін має бути від 3 до 80 символів."),
        ],
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введіть email."),
            Email(message="Некоректний формат email."),
            Length(max=120),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Введіть пароль."),
            Length(min=6, message="Пароль має містити щонайменше 6 символів."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Підтвердіть пароль."),
            EqualTo("password", message="Паролі мають співпадати."),
        ],
    )
    submit = SubmitField("Зареєструватися")

    def validate_username(self, username: StringField) -> None:
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Користувач з таким ім'ям уже існує.")

    def validate_email(self, email: StringField) -> None:
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Цей email уже зареєстровано.")