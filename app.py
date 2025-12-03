from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_analytics import Analytics
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from dotenv import load_dotenv
from markupsafe import escape, Markup
import os

load_dotenv()
app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'KeyV3_rysecret')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///userdata.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
#app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')

#[NEVER TESTED] Idea for Google Analytics integration [NEVER TESTED]
#google_analytics_id = os.getenv('GOOGLE_ANALYTICS_ID')
#if google_analytics_id:
#    app.config['ANALYTICS'] = {
#        'GOOGLE_UNIVERSAL_ANALYTICS': {
#            'ACCOUNT': google_analytics_id
#        }
#    }

#[UNUSED] Create upload folder if it doesn't exist [UNUSED]
#os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
#os.makedirs('static/images', exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

#Flask Analytics
Analytics(app)

@app.template_filter('nl2br')
def nl2br_filter(text):
    if not text:
        return ''
    safe_text = escape(text)
    formatted_text = safe_text.replace('\n', Markup('<br>'))

    return formatted_text

#M2m user likes
user_post_likes = db.Table('user_post_likes',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('post_id', db.Integer, db.ForeignKey('post.id'), primary_key=True),
    db.Column('liked_at', db.DateTime, default=datetime.utcnow)
)

#M2m user dislikes
user_post_dislikes = db.Table('user_post_dislikes',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('post_id', db.Integer, db.ForeignKey('post.id'), primary_key=True),
    db.Column('disliked_at', db.DateTime, default=datetime.utcnow)
)

##############
#  ___  ___  #
# |   \| _ ) #
# | |) | _ \ #
# |___/|___/ #
#  DATABASE  #
##############

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    bio = db.Column(db.Text)
    is_admin = db.Column(db.Boolean, default=False)
    posts = db.relationship('Post', backref='author', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='author', lazy=True, cascade='all, delete-orphan')
    liked_posts = db.relationship('Post', secondary=user_post_likes, backref='liked_by', lazy='dynamic')
    disliked_posts = db.relationship('Post', secondary=user_post_dislikes, backref='disliked_by', lazy='dynamic')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')
    
    def like_count(self):
        return len(self.liked_by)

    def dislike_count(self):
        return len(self.disliked_by)

    def __repr__(self):
        return f'<Post {self.title}>'

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)

    def __repr__(self):
        return f'<Comment {self.id} by {self.author.username}>'

class ProfileComment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    commenter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # commenter
    profile_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # commented

    commenter = db.relationship('User', foreign_keys=[commenter_id], backref='profile_comments_made')
    profile_owner = db.relationship('User', foreign_keys=[profile_id], backref='profile_comments_received')

    def __repr__(self):
        return f'<ProfileComment {self.id} by {self.commenter.username}>'

class PostView(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # None for no names
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(200))
    viewed_at = db.Column(db.DateTime, default=datetime.utcnow)

    post = db.relationship('Post', backref='views')
    user = db.relationship('User', backref='post_views')

    def __repr__(self):
        return f'<PostView {self.id} for Post {self.post_id}>'

with app.app_context():
    db.create_all()

# User loader
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Admin flash
def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You must be an admin to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function





#                                 __                         
#                                |  \                        
#  ______    ______   __    __  _| $$_     ______    _______ 
# /      \  /      \ |  \  |  \|   $$ \   /      \  /       \
#|  $$$$$$\|  $$$$$$\| $$  | $$ \$$$$$$  |  $$$$$$\|  $$$$$$$
#| $$   \$$| $$  | $$| $$  | $$  | $$ __ | $$    $$ \$$    \ 
#| $$      | $$__/ $$| $$__/ $$  | $$|  \| $$$$$$$$ _\$$$$$$\
#| $$       \$$    $$ \$$    $$   \$$  $$ \$$     \|       $$
# \$$        \$$$$$$   \$$$$$$     \$$$$   \$$$$$$$ \$$$$$$$ 
                                                            
                                                            
                                                            
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template('index.html', posts=posts, page_theme='home', page_type='admin')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        bio = request.form.get('bio', '').strip()


        
        # checker
        if not username or not email or not password:
            flash('Username, email, and password are required.', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username Taken.', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
        

        
        user = User(username=username, email=email, bio=bio)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', page_type='input')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.username}!', 'success')
            
            # Next page
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html', page_type='input')

@app.route('/logout')
@login_required
def logout():
    username = current_user.username
    logout_user()
    flash(f'Goodbye, {username}! You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/post/new', methods=['GET', 'POST'])
@login_required
def new_post():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title or not content:
            flash('Title and content are required.', 'danger')
            return render_template('new_post.html', page_type='input')

        post = Post(title=title, content=content, user_id=current_user.id)
        db.session.add(post)
        db.session.commit()

        flash('Post created successfully!', 'success')
        return redirect(url_for('view_post', post_id=post.id))

    return render_template('new_post.html', page_type='input')

@app.route('/post/<int:post_id>')
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()

    # Track post view
    user_id = current_user.id if current_user.is_authenticated else None
    ip_address = request.remote_addr

    # Check uid ip
    existing_view = None
    if user_id:
        # Check by uid
        existing_view = PostView.query.filter_by(post_id=post_id, user_id=user_id).first()
    else:
        # Check by no name IP 
        existing_view = PostView.query.filter_by(post_id=post_id, ip_address=ip_address, user_id=None).first()

    #Create a new view if one doesn't exist
    if not existing_view:
        user_agent = request.headers.get('User-Agent', '')[:200]
        post_view = PostView(
            post_id=post_id,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(post_view)
        db.session.commit()

    return render_template('view_post.html', post=post, comments=comments, page_type='home')

@app.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != current_user.id:
        flash('You can only edit your own posts.', 'danger')
        return render_template('edit_post.html', post=post, page_type='input')

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'danger')
            return render_template('edit_post.html', post=post, page_type='input')

        post.title = title
        post.content = content
        post.updated_at = datetime.utcnow()
        db.session.commit()

        flash('Post updated successfully!', 'success')
        return redirect(url_for('view_post', post_id=post.id))

    return render_template('edit_post.html', post=post, page_type='input')

@app.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != current_user.id:
        flash('You can only delete your own posts.', 'danger')
        return redirect(url_for('view_post', post_id=post.id))
    
    db.session.delete(post)
    db.session.commit()
    
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('my_posts'))

@app.route('/post/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    post = Post.query.get_or_404(post_id)

    # Remove dislike
    if post in current_user.disliked_posts:
        current_user.disliked_posts.remove(post)

    if post in current_user.liked_posts:
        current_user.liked_posts.remove(post)
        db.session.commit()
        flash('Post unliked.', 'info')
    else:
        current_user.liked_posts.append(post)
        db.session.commit()
        flash('Post liked!', 'success')

    return redirect(url_for('view_post', post_id=post_id))

@app.route('/post/<int:post_id>/dislike', methods=['POST'])
@login_required
def dislike_post(post_id):
    post = Post.query.get_or_404(post_id)

    # Remove like
    if post in current_user.liked_posts:
        current_user.liked_posts.remove(post)

    if post in current_user.disliked_posts:
        current_user.disliked_posts.remove(post)
        db.session.commit()
        flash('Post undisliked.', 'info')
    else:
        current_user.disliked_posts.append(post)
        db.session.commit()
        flash('Post disliked.', 'info')

    return redirect(url_for('view_post', post_id=post_id))

@app.route('/post/<int:post_id>/comment', methods=['POST'])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    content = request.form.get('content', '').strip()
    
    if not content:
        flash('Comment cannot be empty.', 'danger')
        return redirect(url_for('view_post', post_id=post_id))
    
    comment = Comment(content=content, user_id=current_user.id, post_id=post_id)
    db.session.add(comment)
    db.session.commit()
    
    flash('Comment added successfully!', 'success')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    
    if comment.user_id != current_user.id:
        flash('You can only delete your own comments.', 'danger')
        return redirect(url_for('view_post', post_id=comment.post_id))
    
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    
    flash('Comment deleted successfully!', 'success')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/my-posts')
@login_required
def my_posts():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(user_id=current_user.id).order_by(
        Post.created_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    return render_template('my_posts.html', posts=posts, page_type='posts')

@app.route('/profile')
@login_required
def profile():
    post_count = Post.query.filter_by(user_id=current_user.id).count()
    comment_count = Comment.query.filter_by(user_id=current_user.id).count()
    return render_template('profile.html', post_count=post_count, comment_count=comment_count, page_type='profile')

@app.route('/view-profile')
@login_required
def view_profile():
    # look into mirror
    return redirect(url_for('view_user', user_id=current_user.id))

@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        bio = request.form.get('bio', '').strip()
        current_user.bio = bio
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))

    return render_template('edit_profile.html', page_type='profile')

@app.route('/users')
def users():
    all_users = User.query.order_by(User.username).all()
    return render_template('users.html', users=all_users, page_type='profile')

@app.route('/user/<int:user_id>', methods=['GET', 'POST'])
def view_user(user_id):
    user = User.query.get_or_404(user_id)
    posts = Post.query.filter_by(user_id=user_id).order_by(Post.created_at.desc()).limit(10).all()
    post_count = Post.query.filter_by(user_id=user_id).count()
    comment_count = Comment.query.filter_by(user_id=user_id).count()
    profile_comments = ProfileComment.query.filter_by(profile_id=user_id).order_by(ProfileComment.created_at.desc()).all()

    if request.method == 'POST' and current_user.is_authenticated:
        content = request.form.get('content')
        if content:
            profile_comment = ProfileComment(content=content, commenter_id=current_user.id, profile_id=user_id)
            db.session.add(profile_comment)
            db.session.commit()
            flash('Comment added!', 'success')
            return redirect(url_for('view_user', user_id=user_id))

    return render_template('view_user.html', user=user, posts=posts, post_count=post_count, comment_count=comment_count, profile_comments=profile_comments, page_type='users')

@app.route('/profile-comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_profile_comment(comment_id):
    comment = ProfileComment.query.get_or_404(comment_id)

    # who.ru?
    if comment.commenter_id != current_user.id and comment.profile_id != current_user.id and not current_user.is_admin:
        flash('You can only delete your own comments or comments on your profile.', 'danger')
        return redirect(url_for('view_user', user_id=comment.profile_id))

    profile_id = comment.profile_id
    db.session.delete(comment)
    db.session.commit()

    flash('Comment deleted successfully!', 'success')
    return redirect(url_for('view_user', user_id=profile_id))

@app.route('/about')
def about():
    return render_template('about.html', page_type='home')




# Must be logged in to access admin!!
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin_dashboard'))  
    
    if request.method == 'POST':
        admin_password = request.form.get('admin_password', '')
        correct_password = os.getenv('ADMIN_PASSWORD', 'admin123')
        
        if admin_password == correct_password:
            if current_user.is_authenticated:
                current_user.is_admin = True
                db.session.commit()
                flash('Admin access granted!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('1. Login to your account first 2. Then access admin.')
                return redirect(url_for('login'))
        else:
            flash('Incorrect admin password.', 'danger')
    
    return render_template('admin/admin_login.html', page_type='admin-input')


@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_users = User.query.count()
    total_posts = Post.query.count()
    total_comments = Comment.query.count()
    total_views = PostView.query.count()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_posts = Post.query.order_by(Post.created_at.desc()).limit(5).all()

    return render_template('admin/admin_dashboard.html',
                         total_users=total_users,
                         total_posts=total_posts,
                         total_comments=total_comments,
                         total_views=total_views,
                         recent_users=recent_users,
                         recent_posts=recent_posts,
                         page_type='admin')

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/admin_users.html', users=users, page_type='admin')

@app.route('/admin/posts')
@login_required
@admin_required
def admin_posts():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/admin_posts.html', posts=posts, page_type='admin')

@app.route('/admin/comments')
@login_required
@admin_required
def admin_comments():
    page = request.args.get('page', 1, type=int)
    comments = Comment.query.order_by(Comment.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/admin_comments.html', comments=comments, page_type='admin')

@app.route('/admin/analytics')
@login_required
@admin_required
def admin_analytics():
    # Total views
    total_views = PostView.query.count()

    # Most viewed posts
    from sqlalchemy import func
    most_viewed_posts = db.session.query(
        Post, func.count(PostView.id).label('view_count')
    ).join(PostView).group_by(Post.id).order_by(func.count(PostView.id).desc()).limit(10).all()

    # Recent views
    recent_views = PostView.query.order_by(PostView.viewed_at.desc()).limit(20).all()

    # Views by post
    post_view_data = db.session.query(
        Post.title, func.count(PostView.id).label('views')
    ).join(PostView).group_by(Post.id).order_by(func.count(PostView.id).desc()).all()

    return render_template('admin/admin_analytics.html',
                         total_views=total_views,
                         most_viewed_posts=most_viewed_posts,
                         recent_views=recent_views,
                         post_view_data=post_view_data,
                         page_type='admin')

@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash('Nuh-uh', 'danger')
        return redirect(url_for('admin_users'))

    username = user.username
    db.session.delete(user)
    db.session.commit()

    flash(f'User {username} has been erased.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/user/<int:user_id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def admin_toggle_admin(user_id):
    user = User.query.get_or_404(user_id)

    user.is_admin = not user.is_admin
    db.session.commit()

    status = 'granted' if user.is_admin else 'revoked'
    flash(f'Admin access {status} for {user.username}.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/post/<int:post_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    title = post.title

    db.session.delete(post)
    db.session.commit()

    flash(f'Post "{title}" has been erased.', 'success')
    return redirect(url_for('admin_posts'))

@app.route('/admin/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)

    db.session.delete(comment)
    db.session.commit()

    flash('Comment has been erased.', 'success')
    return redirect(url_for('admin_comments'))

# ErrorZzz
@app.errorhandler(404)
def not_found_error(error):
    return render_template('Error/404.html', page_type='error'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('Error/500.html', page_type='error'), 500

if __name__ == '__main__':
    debug_mode = os.getenv('DEBUG', 'True').lower() == 'true'
    app.run(debug=debug_mode)