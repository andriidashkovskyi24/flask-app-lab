from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import select
from app import db
from app.posts import post_bp
from app.posts.forms import PostForm
from app.posts.models import Post, Tag


@post_bp.route("/")
@login_required
def all_posts():
    stmt = select(Post).order_by(Post.id.desc())
    posts = db.session.scalars(stmt).all()
    return render_template("all_posts.html", title="All Posts", posts=posts)


@post_bp.route("/add_post", methods=["GET", "POST"])
@login_required
def add_post():
    form = PostForm()
    if form.validate_on_submit():
        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data,
            category=form.category.data,
            user_id=current_user.id,
        )
        if form.tags.data:
            selected_tags = db.session.scalars(
                select(Tag).where(Tag.id.in_(form.tags.data))
            ).all()
            new_post.tags.extend(selected_tags)

        db.session.add(new_post)
        db.session.commit()
        flash("Post created!", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template("add_post.html", title="Add Post", form=form)


@post_bp.route("/<int:id>")
@login_required
def detail_post(id):
    post = db.session.get(Post, id)
    if post is None:
        abort(404)
    return render_template("detail_post.html", title=post.title, post=post)


@post_bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(id):
    post = db.session.get(Post, id)
    if post is None:
        abort(404)
    if post.user_id != current_user.id:
        abort(403)

    form = PostForm(obj=post)
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.is_active.data
        post.posted = form.publish_date.data
        post.category = form.category.data

        if form.tags.data:
            selected_tags = db.session.scalars(
                select(Tag).where(Tag.id.in_(form.tags.data))
            ).all()
            post.tags = list(selected_tags)
        else:
            post.tags = []

        db.session.commit()
        flash("Post updated!", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    if not form.is_submitted():
        form.publish_date.data = post.posted
        form.tags.data = [t.id for t in post.tags]

    return render_template("add_post.html", title="Edit Post", form=form)


@post_bp.route("/<int:id>/delete", methods=["POST"])
@login_required
def delete_post(id):
    post = db.session.get(Post, id)
    if post is None:
        abort(404)
    if post.user_id != current_user.id:
        abort(403)

    db.session.delete(post)
    db.session.commit()
    flash("Post deleted!", "success")
    return redirect(url_for("posts.all_posts"))