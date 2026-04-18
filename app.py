import os
import re
from datetime import datetime
from urllib.parse import quote_plus

from flask import (Flask, render_template, request, redirect,
                   url_for, flash, jsonify, abort)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash
from slugify import slugify

from models import db, User, Post, Category, Comment

# ─── App Setup ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-3x7q9z')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ─── Custom Jinja2 Filters ────────────────────────────────────────────────────
@app.template_filter('urlencode')
def urlencode_filter(s):
    return quote_plus(str(s))


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── Helpers ──────────────────────────────────────────────────────────────────
def make_unique_slug(title, exclude_id=None):
    """Generate a URL slug, appending a number if it already exists."""
    base = slugify(title)
    slug = base
    n = 1
    while True:
        q = Post.query.filter_by(slug=slug)
        if exclude_id:
            q = q.filter(Post.id != exclude_id)
        if not q.first():
            return slug
        slug = f"{base}-{n}"
        n += 1


def strip_html(text):
    return re.sub(r'<[^>]+>', '', text or '')


def auto_excerpt(content, length=200):
    plain = strip_html(content)
    return plain[:length].rsplit(' ', 1)[0] + '…' if len(plain) > length else plain


def seed_data():
    """Seed default categories and demo content on first run."""
    # ── Categories ──────────────────────────────────────────────────
    if Category.query.count() == 0:
        cats = [
            ('Technology', 'technology', '#00d4ff'),
            ('Life',       'life',       '#7c3aed'),
            ('Travel',     'travel',     '#10b981'),
            ('Food',       'food',       '#f59e0b'),
            ('Design',     'design',     '#ec4899'),
            ('Coding',     'coding',     '#3b82f6'),
        ]
        for name, sl, color in cats:
            db.session.add(Category(name=name, slug=sl, color=color))
        db.session.commit()

    # ── Demo Admin User ─────────────────────────────────────────────
    if User.query.count() == 0:
        admin = User(
            username='admin',
            email='admin@theblog.dev',
            password_hash=generate_password_hash('admin123'),
            bio='Welcome to TheBlog! I write about tech, design, travel, and the art of living well. Passionate about building things and sharing ideas.',
            avatar_url='',
            is_admin=True,
        )
        db.session.add(admin)
        db.session.commit()

        # ── Sample Posts ────────────────────────────────────────────
        tech_cat  = Category.query.filter_by(slug='technology').first()
        life_cat  = Category.query.filter_by(slug='life').first()
        travel_cat= Category.query.filter_by(slug='travel').first()
        food_cat  = Category.query.filter_by(slug='food').first()
        design_cat= Category.query.filter_by(slug='design').first()
        coding_cat= Category.query.filter_by(slug='coding').first()

        sample_posts = [
            {
                'title': 'The Future of Artificial Intelligence: What to Expect in 2026',
                'slug': 'future-of-artificial-intelligence-2026',
                'category': tech_cat,
                'cover_image': 'https://images.unsplash.com/photo-1677442135703-1787eea5ce01?w=1200&auto=format&fit=crop',
                'excerpt': 'AI is evolving at an unprecedented pace. Here\'s what the next wave of intelligent systems means for developers, designers, and society at large.',
                'content': '''<h2>A New Era of Intelligence</h2>
<p>Artificial Intelligence has crossed a threshold that few anticipated so soon. The systems being deployed today are not just faster versions of yesterday\'s tools — they are fundamentally different in how they reason, create, and interact with the world.</p>
<h2>Large Language Models Grow Up</h2>
<p>We are no longer talking about autocomplete on steroids. Modern LLMs can write production-quality code, synthesize complex research, and maintain nuanced multi-turn conversations that feel genuinely human. The key shift is <strong>reasoning under uncertainty</strong> — models that can say "I don\'t know" and mean it.</p>
<blockquote>"The best models are no longer just pattern matchers — they are starting to build internal world models." — Researcher, DeepMind</blockquote>
<h2>What Developers Need to Know</h2>
<p>If you are building software today, AI is not optional — it\'s infrastructure. Here are the three things every developer should be doing:</p>
<ul>
<li>Integrate AI-assisted coding into your workflow (Copilot, Cursor, Codeium)</li>
<li>Learn prompt engineering as a first-class skill</li>
<li>Understand the ethics of what you ship</li>
</ul>
<h2>The Road Ahead</h2>
<p>Expect 2026 to bring multimodal agents that can see, speak, and act autonomously across software environments. The question is no longer <em>if</em> AI will transform your industry — it\'s <em>how fast</em>.</p>''',
                'views': 1840,
            },
            {
                'title': 'Why Slow Mornings Are the Secret to High Performance',
                'slug': 'slow-mornings-high-performance',
                'category': life_cat,
                'cover_image': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&auto=format&fit=crop',
                'excerpt': 'The hustle culture myth is crumbling. The most productive people I know all share one unusual habit — they start slow.',
                'content': '''<h2>The Myth of the 4AM Club</h2>
<p>Social media is flooded with productivity gurus who wake at 4AM, cold plunge, meditate, journal, and exercise before 6AM. It sounds inspiring. In practice, for most people, it\'s exhausting and unsustainable.</p>
<p>The real secret to high performance isn\'t <strong>doing more early</strong>. It\'s protecting the quality of your first waking hours so that your mind arrives at meaningful work ready — not depleted.</p>
<h2>What a Slow Morning Actually Looks Like</h2>
<p>A slow morning is not lazy. It is intentional. It means:</p>
<ul>
<li>No phone for at least 30 minutes after waking</li>
<li>A warm drink enjoyed without multitasking</li>
<li>Some form of movement — even a 10-minute walk</li>
<li>A single clear intention for the day</li>
</ul>
<h2>The Neuroscience Behind It</h2>
<p>When you wake up, your brain is in a theta wave state — deeply creative, associative, and relaxed. Bombarding it with notifications, news, and social media immediately throws it into a reactive, cortisol-spiked state. You lose your best cognitive hours before breakfast.</p>
<blockquote>Protecting your morning attention is protecting your most valuable asset.</blockquote>
<h2>Try It for One Week</h2>
<p>The challenge is simple: for seven days, do not touch your phone until you have been awake for 45 minutes. Track how you feel. I promise you\'ll never go back.</p>''',
                'views': 2310,
            },
            {
                'title': 'Hidden Gems of Southeast Asia: Beyond Bali and Bangkok',
                'slug': 'hidden-gems-southeast-asia',
                'category': travel_cat,
                'cover_image': 'https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=1200&auto=format&fit=crop',
                'excerpt': 'Bali is beautiful. Bangkok is electric. But the real magic of Southeast Asia hides in places most tourists never find.',
                'content': '''<h2>Why Go Off the Beaten Path?</h2>
<p>Tourism has transformed Bali and Bangkok into polished, curated experiences. They are still wonderful — but they no longer surprise you. If you want to feel that electric sense of discovery that travel should provide, you need to go deeper.</p>
<h2>Kampot, Cambodia</h2>
<p>A sleepy riverside town famous for its pepper plantations and colonial architecture. Rent a bicycle, cycle through pepper farms at twilight, and eat freshly caught river prawns at a floating restaurant. The pace of life here is a radical act of slowness.</p>
<h2>Phong Nha, Vietnam</h2>
<p>Home to the world\'s largest cave system, Phong Nha is Vietnam at its most dramatic. Rent a motorbike and drive through karst mountains wrapped in jungle fog. The Son Doong cave — large enough to have its own weather system — is a once-in-a-lifetime experience.</p>
<h2>Hsipaw, Myanmar</h2>
<p>A hill town that requires a legendary train journey across the Gokteik Viaduct to reach. The village is a base for trekking through ethnic minority villages where mobile signals disappear and life moves at the rhythm of rice farming.</p>
<blockquote>The best destinations are the ones that demand effort to reach.</blockquote>
<h2>Plan Your Own Discovery</h2>
<p>The formula is simple: take the popular destination, look at what\'s three to five hours away by bus, and go there instead. You\'ll spend less, see more, and meet travelers worth knowing.</p>''',
                'views': 987,
            },
            {
                'title': 'Mastering Python Decorators: From Basics to Real-World Patterns',
                'slug': 'mastering-python-decorators',
                'category': coding_cat,
                'cover_image': 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=1200&auto=format&fit=crop',
                'excerpt': 'Decorators are one of Python\'s most powerful and misunderstood features. This guide takes you from @staticmethod to building your own caching and auth systems.',
                'content': '''<h2>What Is a Decorator?</h2>
<p>A decorator is a function that takes another function and returns a modified version of it. At its heart, it\'s just syntactic sugar for a higher-order function pattern that Python makes look elegant.</p>
<pre><code>def my_decorator(func):
    def wrapper(*args, **kwargs):
        print("Before")
        result = func(*args, **kwargs)
        print("After")
        return result
    return wrapper

@my_decorator
def say_hello():
    print("Hello!")</code></pre>
<h2>The functools.wraps Secret</h2>
<p>Always use <code>@functools.wraps(func)</code> inside your wrapper. Without it, your decorated function loses its <code>__name__</code>, <code>__doc__</code>, and other metadata — which breaks introspection, testing, and debugging.</p>
<h2>Real-World Patterns</h2>
<h3>1. Rate Limiting</h3>
<p>Decorators are perfect for cross-cutting concerns like rate limiting API endpoints, logging execution time, caching expensive computations, and enforcing authentication — exactly what Flask does with <code>@login_required</code>.</p>
<h3>2. Retry Logic</h3>
<pre><code>def retry(times=3):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator</code></pre>
<h2>When NOT to Use Decorators</h2>
<p>Decorators hide logic. When a reader calls your function, they may not realize it\'s wrapped in three layers of behaviour. Use them for <em>universal</em> concerns — not business logic that should be explicit.</p>''',
                'views': 1523,
            },
            {
                'title': 'The Art of Dark Mode Design: Principles Every Designer Should Know',
                'slug': 'art-of-dark-mode-design',
                'category': design_cat,
                'cover_image': 'https://images.unsplash.com/photo-1545239351-ef35f43d514b?w=1200&auto=format&fit=crop',
                'excerpt': 'Dark mode done right is one of the most satisfying UI experiences. Done wrong, it gives you eye strain and headaches. Here\'s how to do it right.',
                'content': '''<h2>Why Dark Mode Is Hard</h2>
<p>Most designers approach dark mode by inverting their light palette. This is a mistake. Dark mode is not about black backgrounds — it is about <strong>perceived depth, contrast ratios, and the physics of light on dark surfaces</strong>.</p>
<h2>The Core Principles</h2>
<h3>1. Never Use Pure Black</h3>
<p>Pure <code>#000000</code> backgrounds create harsh contrast and make glowing UI elements look like screens on fire. Use deep navy (<code>#050d1a</code>) or charcoal (<code>#121212</code>) — surfaces that feel dark but not aggressive.</p>
<h3>2. Elevation Through Lightness</h3>
<p>In light mode, shadows create depth. In dark mode, elevation is communicated by making higher surfaces <em>lighter</em>, not by adding shadows. A card at 1dp elevation is slightly lighter than the background. A modal at 16dp is noticeably lighter.</p>
<h3>3. Desaturate Your Colors</h3>
<p>Fully saturated colors that look great on white feel visually violent on dark backgrounds. Shift your saturation down 10–20% for dark mode variants.</p>
<h3>4. Mind Your Text Contrast</h3>
<p>WCAG 2.1 requires 4.5:1 contrast ratio for normal text. Pure white on dark backgrounds often <em>over-contrasts</em> — creating visual vibration. Try <code>#e8f4ff</code> instead of <code>#ffffff</code> for primary text.</p>
<h2>Glassmorphism in Dark Mode</h2>
<p>The frosted glass effect — achieved with <code>backdrop-filter: blur()</code> — is stunning in dark mode because the layering of semi-transparent surfaces creates natural depth. The key is restraint: one or two blur layers maximum.</p>
<blockquote>Good dark mode design whispers. Bad dark mode design shouts.</blockquote>''',
                'views': 2105,
            },
            {
                'title': 'Ramen Beyond Borders: A Journey Through Japan\'s Soul Food',
                'slug': 'ramen-beyond-borders-japan',
                'category': food_cat,
                'cover_image': 'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=1200&auto=format&fit=crop',
                'excerpt': 'Ramen is not a dish. It is a language. A bowl communicates region, season, philosophy, and history. Here is how to read it.',
                'content': '''<h2>The Five Pillars of a Bowl</h2>
<p>Every ramen bowl is defined by five elements: the <em>tare</em> (seasoning concentrate), the <em>broth</em>, the <em>fat</em>, the <em>noodles</em>, and the <em>toppings</em>. Master chefs spend years on a single element — usually the broth.</p>
<h2>Regional Dialects</h2>
<h3>Sapporo — Miso Ramen</h3>
<p>Born from Hokkaido\'s cold winters, Sapporo ramen is built for survival. Rich miso tare, pork-based broth fortified with lard, thick wavy noodles, corn, butter, and snow crab. It is the most warming bowl in existence.</p>
<h3>Tokyo — Shoyu Ramen</h3>
<p>The classic. Clear, amber-brown chicken and dashi broth seasoned with soy tare. Delicate, precise, and endlessly debated. The noodles are thin, slightly wavy, and perfectly al dente.</p>
<h3>Fukuoka — Hakata Tonkotsu</h3>
<p>Bone broth boiled at high heat for twelve or more hours until collagen transforms the liquid into something so rich it coats your lips. Thin straight noodles, chashu pork, pickled ginger. Primal and addictive.</p>
<h2>How to Eat Ramen Like a Local</h2>
<ul>
<li>Eat fast — noodles overcook in their own heat within minutes</li>
<li>Slurp loudly — this is not rudeness, it cools the noodles and aerates flavour</li>
<li>Request <em>kaedama</em> — a noodle refill to finish the remaining broth</li>
<li>Never mix away a tonkotsu\'s toppings — layer each bite</li>
</ul>
<blockquote>A bowl of ramen is the most honest meal you can eat. It hides nothing.</blockquote>''',
                'views': 743,
            },
            {
                'title': 'Building Your Second Brain: The Complete PKM System',
                'slug': 'building-your-second-brain-pkm',
                'category': life_cat,
                'cover_image': 'https://images.unsplash.com/photo-1455390582262-044cdead277a?w=1200&auto=format&fit=crop',
                'excerpt': 'Your mind is for having ideas, not storing them. A Personal Knowledge Management system changes everything about how you learn and create.',
                'content': '''<h2>The Problem with Your Memory</h2>
<p>You read something insightful. You feel the idea click into place. Two weeks later, it is gone — or worse, vague and context-free. The human brain is magnificent at making connections and terrible at storage. We need external systems.</p>
<h2>The CODE Framework</h2>
<p>Tiago Forte\'s Building a Second Brain proposes a simple framework: <strong>Capture, Organise, Distil, Express</strong>.</p>
<ul>
<li><strong>Capture</strong> — Save everything that resonates (highlights, quotes, voice memos, screenshots)</li>
<li><strong>Organise</strong> — Sort by project, area, resource, or archive (PARA)</li>
<li><strong>Distil</strong> — Progressive summarisation: bold, highlight, extract</li>
<li><strong>Express</strong> — Create something from your notes</li>
</ul>
<h2>The Best Tools in 2026</h2>
<p><strong>Obsidian</strong> remains the gold standard for linked thinking — markdown files you own, powerful graph view, and a plugin ecosystem that extends functionality infinitely. <strong>Notion</strong> is better for project management and databases. <strong>Logseq</strong> is ideal for daily journaling and outlining.</p>
<p>The tool matters less than the habit. A system used inconsistently is worse than no system at all.</p>
<h2>Starting Small</h2>
<p>You do not need to architect the perfect system before starting. Begin with one inbox: a single note called "Capture" where everything lands. Process it weekly. Build structure only where friction demands it.</p>
<blockquote>The goal is not to have a perfect note-taking system. The goal is to become someone who creates regularly.</blockquote>''',
                'views': 1678,
            },
            {
                'title': 'CSS Grid vs Flexbox: When to Use Each (With Real Examples)',
                'slug': 'css-grid-vs-flexbox',
                'category': coding_cat,
                'cover_image': 'https://images.unsplash.com/photo-1547658719-da2b51169166?w=1200&auto=format&fit=crop',
                'excerpt': 'The debate rages on in every developer\'s mind. The truth is they solve different problems — and knowing which to reach for makes the difference between clean layouts and CSS soup.',
                'content': '''<h2>They Solve Different Problems</h2>
<p>This is the insight that ends all confusion: <strong>Flexbox is for one-dimensional layouts</strong> (a row or a column). <strong>Grid is for two-dimensional layouts</strong> (rows AND columns simultaneously). Once this clicks, the choice is almost always obvious.</p>
<h2>When to Use Flexbox</h2>
<ul>
<li>Navigation bars (all items in a row, with flexible spacing)</li>
<li>Card action areas (icon + text + button aligned horizontally)</li>
<li>Centering a single element vertically and horizontally</li>
<li>Any layout where you think of items flowing like text</li>
</ul>
<pre><code>/* Perfect flexbox use case */
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}</code></pre>
<h2>When to Use Grid</h2>
<ul>
<li>Page-level layout (header, sidebar, main, footer)</li>
<li>Card grids where rows and columns must align</li>
<li>Magazine-style layouts with irregular cell sizes</li>
<li>Any layout where rows and columns must be coordinated</li>
</ul>
<pre><code>/* Perfect grid use case */
.post-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}</code></pre>
<h2>The Real Answer</h2>
<p>Use both. Grid for the macro layout of your page. Flexbox for the micro layout within components. They complement each other — grid establishes the architecture, flexbox handles the furniture arrangement within rooms.</p>
<blockquote>Flexbox = one axis. Grid = two axes. That\'s it. Everything else follows from this.</blockquote>''',
                'views': 2890,
            },
        ]

        for data in sample_posts:
            post = Post(
                title=data['title'],
                slug=data['slug'],
                content=data['content'],
                excerpt=data['excerpt'],
                cover_image=data.get('cover_image', ''),
                status='published',
                views=data.get('views', 0),
                author_id=admin.id,
                category_id=data['category'].id if data.get('category') else None,
            )
            db.session.add(post)

        db.session.commit()

        # ── Sample Comments ─────────────────────────────────────────
        first_post = Post.query.filter_by(slug='future-of-artificial-intelligence-2026').first()
        if first_post:
            sample_comments = [
                ('Alice Chen', 'alice@example.com', 'Brilliant breakdown of where AI is headed. The point about reasoning under uncertainty is exactly what separates current models from true general intelligence.'),
                ('Marcus Webb', '', 'The section on developer workflow is gold. I\'ve already switched to Cursor and the productivity jump is real.'),
                ('Priya Sharma', 'priya@example.com', 'I\'d love a follow-up post specifically on agentic AI systems — the ones that can take multi-step actions in real environments.'),
            ]
            for name, email, body in sample_comments:
                db.session.add(Comment(author_name=name, author_email=email, body=body, post_id=first_post.id))
            db.session.commit()


# ─── Context Processors ───────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    return {
        'categories': Category.query.order_by(Category.name).all(),
        'now': datetime.utcnow(),
    }


# ─── Routes: Public ───────────────────────────────────────────────────────────
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    posts = (Post.query
             .filter_by(status='published')
             .order_by(Post.created_at.desc())
             .paginate(page=page, per_page=6, error_out=False))
    featured = (Post.query
                .filter_by(status='published')
                .order_by(Post.views.desc())
                .first())
    return render_template('index.html', posts=posts, featured=featured)


@app.route('/post/<slug>')
def post_detail(slug):
    post = Post.query.filter_by(slug=slug, status='published').first_or_404()
    post.views += 1
    db.session.commit()
    comments = post.comments.order_by(Comment.created_at.desc()).all()
    related = (Post.query
               .filter(Post.category_id == post.category_id,
                       Post.id != post.id,
                       Post.status == 'published')
               .order_by(Post.created_at.desc())
               .limit(3).all())
    return render_template('post.html', post=post, comments=comments, related=related)


@app.route('/post/<slug>/comment', methods=['POST'])
def add_comment(slug):
    post = Post.query.filter_by(slug=slug, status='published').first_or_404()
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    body = request.form.get('body', '').strip()
    if not name or not body:
        flash('Name and comment are required.', 'error')
        return redirect(url_for('post_detail', slug=slug) + '#comments')
    comment = Comment(author_name=name, author_email=email,
                      body=body, post_id=post.id)
    db.session.add(comment)
    db.session.commit()
    flash('Your comment has been posted!', 'success')
    return redirect(url_for('post_detail', slug=slug) + '#comments')


@app.route('/category/<slug>')
def category(slug):
    cat = Category.query.filter_by(slug=slug).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = (Post.query
             .filter_by(category_id=cat.id, status='published')
             .order_by(Post.created_at.desc())
             .paginate(page=page, per_page=9, error_out=False))
    return render_template('category.html', category=cat, posts=posts)


@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    posts = (Post.query
             .filter_by(author_id=user.id, status='published')
             .order_by(Post.created_at.desc())
             .all())
    return render_template('profile.html', profile_user=user, posts=posts)


@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    results = []
    if q:
        pattern = f'%{q}%'
        results = (Post.query
                   .filter(Post.status == 'published',
                           (Post.title.ilike(pattern) | Post.content.ilike(pattern)))
                   .order_by(Post.created_at.desc())
                   .all())
    return render_template('search.html', query=q, results=results)


@app.route('/api/search')
def api_search():
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify([])
    pattern = f'%{q}%'
    posts = (Post.query
             .filter(Post.status == 'published',
                     (Post.title.ilike(pattern) | Post.content.ilike(pattern)))
             .limit(5).all())
    return jsonify([{'title': p.title, 'slug': p.slug,
                     'excerpt': auto_excerpt(p.content, 80)} for p in posts])


# ─── Routes: Auth ─────────────────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        if not username or not email or not password:
            flash('All fields are required.', 'error')
        elif password != confirm:
            flash('Passwords do not match.', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
        elif User.query.filter_by(username=username).first():
            flash('Username is already taken.', 'error')
        elif User.query.filter_by(email=email).first():
            flash('Email is already registered.', 'error')
        else:
            is_first = User.query.count() == 0
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                is_admin=is_first,
            )
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash(f'Welcome aboard, {username}! 🎉', 'success')
            return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        user = (User.query.filter_by(email=identifier.lower()).first() or
                User.query.filter_by(username=identifier).first())
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.username}!', 'success')
            nxt = request.args.get('next')
            return redirect(nxt or url_for('index'))
        flash('Invalid credentials. Please try again.', 'error')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ─── Routes: Posts (Auth Required) ────────────────────────────────────────────
@app.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    categories = Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        cover_image = request.form.get('cover_image', '').strip()
        category_id = request.form.get('category_id', type=int)
        status = request.form.get('status', 'draft')
        excerpt = request.form.get('excerpt', '').strip() or auto_excerpt(content)

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('create_post.html', categories=categories)

        slug = make_unique_slug(title)
        post = Post(
            title=title, slug=slug, content=content,
            cover_image=cover_image, excerpt=excerpt,
            category_id=category_id if category_id else None,
            status=status, author_id=current_user.id,
        )
        db.session.add(post)
        db.session.commit()
        flash(f'Post {"published" if status == "published" else "saved as draft"}!', 'success')
        return redirect(url_for('post_detail', slug=slug) if status == 'published'
                        else url_for('dashboard'))
    return render_template('create_post.html', categories=categories)


@app.route('/edit/<slug>', methods=['GET', 'POST'])
@login_required
def edit_post(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author_id != current_user.id and not current_user.is_admin:
        abort(403)
    categories = Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        post.title = request.form.get('title', '').strip()
        post.content = request.form.get('content', '').strip()
        post.cover_image = request.form.get('cover_image', '').strip()
        post.category_id = request.form.get('category_id', type=int) or None
        post.status = request.form.get('status', post.status)
        post.excerpt = request.form.get('excerpt', '').strip() or auto_excerpt(post.content)
        post.slug = make_unique_slug(post.title, exclude_id=post.id)
        post.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Post updated successfully!', 'success')
        return redirect(url_for('post_detail', slug=post.slug)
                        if post.status == 'published' else url_for('dashboard'))
    return render_template('edit_post.html', post=post, categories=categories)


@app.route('/delete/<slug>', methods=['POST'])
@login_required
def delete_post(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author_id != current_user.id and not current_user.is_admin:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('dashboard'))


# ─── Route: About ────────────────────────────────────────────────────────────
@app.route('/about')
def about():
    total_posts = Post.query.filter_by(status='published').count()
    total_authors = User.query.count()
    total_comments = Comment.query.count()
    return render_template('about.html',
                           total_posts=total_posts,
                           total_authors=total_authors,
                           total_comments=total_comments)


# ─── Routes: Dashboard ────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin:
        posts = Post.query.order_by(Post.created_at.desc()).all()
    else:
        posts = (Post.query
                 .filter_by(author_id=current_user.id)
                 .order_by(Post.created_at.desc()).all())
    stats = {
        'total': len(posts),
        'published': sum(1 for p in posts if p.status == 'published'),
        'drafts': sum(1 for p in posts if p.status == 'draft'),
        'views': sum(p.views for p in posts),
        'comments': sum(p.comment_count for p in posts),
    }
    return render_template('dashboard.html', posts=posts, stats=stats)


@app.route('/profile/<username>/edit', methods=['GET', 'POST'])
@login_required
def edit_profile(username):
    if current_user.username != username:
        abort(403)
    if request.method == 'POST':
        current_user.bio = request.form.get('bio', '').strip()
        current_user.avatar_url = request.form.get('avatar_url', '').strip()
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('profile', username=username))
    return render_template('edit_profile.html', user=current_user)


# ─── Error Handlers ───────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)
