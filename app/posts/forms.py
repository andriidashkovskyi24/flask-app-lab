from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length
from sqlalchemy import select
from app import db
from app.posts.models import Tag
from app.users.models import User

CATEGORIES = [
    ("news", "News"),
    ("publication", "Publication"),
    ("tech", "Tech"),
    ("other", "Other"),
]


class PostForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=2, max=150)])
    content = TextAreaField("Content", render_kw={"rows": 5, "cols": 40}, validators=[DataRequired()])
    publish_date = DateTimeLocalField("Publish Date", format="%Y-%m-%dT%H:%M", default=datetime.now)
    category = SelectField("Category", choices=CATEGORIES, validators=[DataRequired()])
    author_id = SelectField("Author", coerce=int, validators=[DataRequired()])
    tags = SelectMultipleField("Tags", coerce=int, render_kw={"size": 4})
    is_active = BooleanField("Active Post", default=True)
    submit = SubmitField("Add Post")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        users = db.session.scalars(select(User).order_by(User.id)).all()
        self.author_id.choices = [(u.id, u.username) for u in users]

        all_tags = db.session.scalars(select(Tag).order_by(Tag.name)).all()
        self.tags.choices = [(t.id, t.name) for t in all_tags]