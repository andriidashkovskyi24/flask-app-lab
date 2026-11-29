from flask import Blueprint, flash, redirect, render_template, url_for
from sqlalchemy import select
from app import db
from app.posts.forms import PostForm
from app.posts.models import Post

posts_bp = Blueprint("posts", __name__, url_prefix="/posts")


@posts_bp.route("/")
def all_posts():
    stmt = select(Post).order_by(Post.id.desc())
    posts = db.session.scalars(stmt).all()
    return render_template("posts/all_posts.html", title="All Posts", posts=posts)


@posts_bp.route("/add", methods=["GET", "POST"])
def add_post():
    form = PostForm()
    if form.validate_on_submit():
        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            category=form.category.data,
            user_id=form.author_id.data,
        )
        db.session.add(new_post)
        db.session.commit()
        flash("Post created!", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template("posts/add_post.html", title="Add Post", form=form)