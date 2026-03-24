from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime

from .models import Article
from . import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    # show list of articles to guests
    articles = Article.query.order_by(Article.pub_date.desc()).all()
    return render_template('index.html', articles=articles)

@main.route('/article/<int:article_id>')
def article(article_id):
    art = Article.query.get_or_404(article_id)
    return render_template('article.html', article=art)

@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html', name=current_user.username)

# admin section --------------------------------------------------

@main.route('/admin')
@login_required
def admin_dashboard():
    articles = Article.query.order_by(Article.pub_date.desc()).all()
    return render_template('admin/dashboard.html', articles=articles)

@main.route('/new', methods=['GET', 'POST'])
@login_required
def new_article():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        date_str = request.form.get('pub_date', '')
        try:
            pub_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            pub_date = datetime.utcnow().date()
        if not title or not content:
            flash('Title and content are required.')
            return redirect(url_for('main.new_article'))
        art = Article(title=title, content=content, pub_date=pub_date)
        db.session.add(art)
        db.session.commit()
        return redirect(url_for('main.admin_dashboard'))
    return render_template('admin/new_edit.html', article=None)

@main.route('/edit/<int:article_id>', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    art = Article.query.get_or_404(article_id)
    if request.method == 'POST':
        art.title = request.form.get('title', art.title).strip()
        art.content = request.form.get('content', art.content).strip()
        date_str = request.form.get('pub_date', '')
        try:
            art.pub_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
        if not art.title or not art.content:
            flash('Title and content are required.')
            return redirect(url_for('main.edit_article', article_id=article_id))
        db.session.commit()
        return redirect(url_for('main.admin_dashboard'))
    return render_template('admin/new_edit.html', article=art)

@main.route('/delete/<int:article_id>', methods=['POST'])
@login_required
def delete_article(article_id):
    art = Article.query.get_or_404(article_id)
    db.session.delete(art)
    db.session.commit()
    return redirect(url_for('main.admin_dashboard'))
