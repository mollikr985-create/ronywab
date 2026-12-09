import sqlite3
import os
import base64
from flask import Flask, request, redirect, url_for, session, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "rony_mollik_super_secret_key_2026")

DB_NAME = "site_data.db"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASS", "rony1234")

# লোকাল ছবি থাকলে সেগুলো Base64-এ রূপান্তর করার হেল্পার ফাংশন
def load_local_image_base64(filename):
    if os.path.exists(filename):
        with open(filename, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:image/jpeg;base64,{encoded}"
    return None

# ডিফল্ট ছবি (যদি রিপোজিটরিতে 1000237502.jpg, 1000237504.jpg, 1000237500.jpg থাকে তবে অটো নিয়ে নেবে, নাহলে SVG placeholder দেখাবে)
DEFAULT_GALLERY = [
    load_local_image_base64("1000237502.jpg") or "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><rect width='100%25' height='100%25' fill='%231e293b'/><text x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='%2338bdf8' font-size='18'>Rony Mollik 1</text></svg>",
    load_local_image_base64("1000237504.jpg") or "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><rect width='100%25' height='100%25' fill='%231e293b'/><text x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='%23818cf8' font-size='18'>Rony Mollik 2</text></svg>",
    load_local_image_base64("1000237500.jpg") or "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><rect width='100%25' height='100%25' fill='%231e293b'/><text x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='%2338bdf8' font-size='18'>Rony Mollik 3</text></svg>"
]

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    icon TEXT DEFAULT '🔗'
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS gallery (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    caption TEXT,
                    image_data TEXT NOT NULL
                )''')

    defaults = {
        "site_title": "Rony Mollik | Official Profile",
        "badge_text": "✨ Official Social & Portfolio",
        "hero_title": "Rony Mollik",
        "hero_desc": "ওয়েব ডেভেলপমেন্ট, বট কাস্টমাইজেশন, কন্টেন্ট ক্রিয়েশন এবং ডিজিটাল প্রজেক্ট নিয়ে কাজ করছি।",
        "notice_text": "🚀 সব লেটেস্ট আপডেট ও যোগাযোগের জন্য নিচের সোশ্যাল লিংকগুলো ভিজিট করুন।",
        "footer_text": "Making by Rony Mollik © 2026"
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    c.execute("SELECT COUNT(*) FROM links")
    if c.fetchone()[0] == 0:
        default_links = [
            ("Facebook", "https://www.facebook.com/share/1D1YAfxxJD/", "📘"),
            ("TikTok (@rony.mollik506)", "https://www.tiktok.com/@rony.mollik506", "🎵"),
            ("Telegram (@rxrony_xy)", "https://t.me/rxrony_xy", "✈️")
        ]
        c.executemany("INSERT INTO links (title, url, icon) VALUES (?, ?, ?)", default_links)

    c.execute("SELECT COUNT(*) FROM gallery")
    if c.fetchone()[0] == 0:
        sample_gallery = [
            ("Rony Mollik", DEFAULT_GALLERY[0]),
            ("Outdoor Click", DEFAULT_GALLERY[1]),
            ("Profile Moment", DEFAULT_GALLERY[2])
        ]
        c.executemany("INSERT INTO gallery (caption, image_data) VALUES (?, ?)", sample_gallery)

    conn.commit()
    conn.close()

def get_settings():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT key, value FROM settings")
    data = dict(c.fetchall())
    conn.close()
    return data

def get_links():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, title, url, icon FROM links ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_gallery():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, caption, image_data FROM gallery ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    return rows

init_db()

# ==================== HTML TEMPLATES ====================

HOME_HTML = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ s.site_title }}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;600;700&family=Poppins:wght@400;600;700&display=swap');
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Poppins', 'Hind Siliguri', sans-serif; }
        body {
            background: radial-gradient(circle at top, #0f172a, #020617);
            color: #f8fafc;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            padding: 25px 16px;
        }
        .card {
            max-width: 580px;
            width: 100%;
            background: rgba(30, 41, 59, 0.55);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 24px;
            padding: 28px 20px;
            text-align: center;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.65);
        }
        .avatar-wrap {
            width: 112px;
            height: 112px;
            margin: 0 auto 14px;
            border-radius: 50%;
            padding: 3px;
            background: linear-gradient(135deg, #38bdf8, #818cf8, #ec4899);
        }
        .avatar-wrap img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top;
            border-radius: 50%;
            border: 3px solid #0f172a;
            cursor: pointer;
        }
        .badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.14);
            color: #38bdf8;
            padding: 4px 14px;
            border-radius: 50px;
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 10px;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }
        h1 {
            font-size: 28px;
            background: linear-gradient(90deg, #38bdf8, #a5b4fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 8px;
        }
        .desc { color: #94a3b8; font-size: 14.5px; line-height: 1.6; margin-bottom: 18px; }
        .notice {
            background: rgba(56, 189, 248, 0.08);
            border: 1px solid rgba(56, 189, 248, 0.25);
            color: #e2e8f0;
            padding: 10px 14px;
            border-radius: 12px;
            font-size: 13.5px;
            margin-bottom: 20px;
        }
        .links { display: flex; flex-direction: column; gap: 12px; margin-bottom: 24px; }
        .link-btn {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            text-decoration: none;
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.25), rgba(79, 70, 229, 0.25));
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: #f8fafc;
            padding: 13px 18px;
            border-radius: 14px;
            font-weight: 600;
            font-size: 15px;
            transition: all 0.25s ease;
        }
        .link-btn:hover {
            background: linear-gradient(135deg, #0284c7, #4f46e5);
            transform: translateY(-2px);
            box-shadow: 0 8px 22px rgba(2, 132, 199, 0.45);
        }
        .section-title {
            text-align: left;
            font-size: 16px;
            font-weight: 600;
            color: #38bdf8;
            margin-bottom: 12px;
            padding-left: 4px;
        }
        .gallery {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-bottom: 22px;
        }
        .gallery-item {
            position: relative;
            border-radius: 14px;
            overflow: hidden;
            aspect-ratio: 3 / 4;
            border: 1px solid rgba(255, 255, 255, 0.1);
            background: #0f172a;
            cursor: pointer;
        }
        .gallery-item img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top;
            transition: transform 0.3s ease;
        }
        .gallery-item:hover img { transform: scale(1.06); }

        /* Lightbox Modal */
        .modal {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.88);
            z-index: 999;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .modal.active { display: flex; }
        .modal img {
            max-width: 100%;
            max-height: 85vh;
            border-radius: 14px;
            border: 1px solid rgba(56, 189, 248, 0.4);
        }

        .footer {
            font-size: 13px;
            color: #64748b;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 1px solid rgba(255,255,255,0.08);
            padding-top: 14px;
        }
        .admin-link { color: #38bdf8; text-decoration: none; font-size: 12px; }
    </style>
</head>
<body>
    <div class="card">
        {% if gallery %}
        <div class="avatar-wrap" onclick="openModal('{{ gallery[0][2] }}')">
            <img src="{{ gallery[0][2] }}" alt="{{ s.hero_title }}">
        </div>
        {% endif %}

        <span class="badge">{{ s.badge_text }}</span>
        <h1>{{ s.hero_title }}</h1>
        <p class="desc">{{ s.hero_desc }}</p>

        {% if s.notice_text %}
        <div class="notice">{{ s.notice_text }}</div>
        {% endif %}

        <div class="links">
            {% for l in links %}
            <a href="{{ l[2] }}" target="_blank" rel="noopener noreferrer" class="link-btn">
                <span>{{ l[3] }}</span>
                <span>{{ l[1] }}</span>
            </a>
            {% endfor %}
        </div>

        {% if gallery %}
        <div class="section-title">📸 Photo Gallery</div>
        <div class="gallery">
            {% for g in gallery %}
            <div class="gallery-item" onclick="openModal('{{ g[2] }}')">
                <img src="{{ g[2] }}" alt="{{ g[1] or 'Photo' }}">
            </div>
            {% endfor %}
        </div>
        {% endif %}

        <div class="footer">
            <span>{{ s.footer_text }}</span>
            <a href="/admin" class="admin-link">⚙️ Admin</a>
        </div>
    </div>

    <div class="modal" id="imgModal" onclick="closeModal()">
        <img id="modalImg" src="" alt="Preview">
    </div>

    <script>
        function openModal(src) {
            document.getElementById('modalImg').src = src;
            document.getElementById('imgModal').classList.add('active');
        }
        function closeModal() {
            document.getElementById('imgModal').classList.remove('active');
        }
    </script>
</body>
</html>
"""

ADMIN_LOGIN_HTML = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login</title>
    <style>
        body { background: #020617; color: #fff; font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .box { background: #0f172a; padding: 30px; border-radius: 16px; border: 1px solid #38bdf8; width: 90%; max-width: 360px; text-align: center; }
        input { width: 100%; padding: 12px; margin: 12px 0; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #fff; box-sizing: border-box; }
        button { width: 100%; padding: 12px; background: #0284c7; color: #fff; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; }
        .err { color: #f87171; font-size: 14px; margin-bottom: 10px; }
    </style>
</head>
<body>
    <div class="box">
        <h2>🔐 Admin Panel</h2>
        {% if error %}<div class="err">{{ error }}</div>{% endif %}
        <form method="POST">
            <input type="password" name="password" placeholder="অ্যাডমিন পাসওয়ার্ড দিন" required>
            <button type="submit">লগইন করুন</button>
        </form>
        <p style="margin-top:15px;"><a href="/" style="color:#94a3b8; font-size:13px;">← হোমপেজে ফিরুন</a></p>
    </div>
</body>
</html>
"""

ADMIN_DASH_HTML = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Dashboard</title>
    <style>
        body { background: #020617; color: #f8fafc; font-family: sans-serif; padding: 20px; max-width: 680px; margin: auto; }
        .card { background: #0f172a; padding: 20px; border-radius: 14px; border: 1px solid #1e293b; margin-bottom: 20px; }
        h2, h3 { color: #38bdf8; margin-top: 0; }
        label { display: block; font-size: 13px; color: #94a3b8; margin-top: 10px; }
        input, textarea { width: 100%; padding: 10px; margin-top: 5px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #fff; box-sizing: border-box; }
        button { padding: 10px 18px; background: #0284c7; color: #fff; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; margin-top: 14px; }
        .del-btn { background: #dc2626; padding: 6px 12px; font-size: 12px; text-decoration: none; color: #fff; border-radius: 6px; }
        .item-row { display: flex; justify-content: space-between; align-items: center; background: #1e293b; padding: 10px 14px; border-radius: 8px; margin-top: 8px; gap: 10px; }
        .thumb { width: 46px; height: 46px; object-fit: cover; border-radius: 6px; }
        .top-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
    </style>
</head>
<body>
    <div class="top-bar">
        <h2>⚙️ Admin Control</h2>
        <div>
            <a href="/" style="color:#38bdf8; margin-right:15px; text-decoration:none;">View Site</a>
            <a href="/logout" style="color:#f87171; text-decoration:none;">Logout</a>
        </div>
    </div>

    <div class="card">
        <h3>📝 ওয়েবসাইট সেটিংস</h3>
        <form method="POST" action="/admin/update_settings">
            <label>Browser Tab Title</label>
            <input type="text" name="site_title" value="{{ s.site_title }}">

            <label>Top Badge</label>
            <input type="text" name="badge_text" value="{{ s.badge_text }}">

            <label>Name / Main Title</label>
            <input type="text" name="hero_title" value="{{ s.hero_title }}">

            <label>Bio / Description</label>
            <textarea name="hero_desc" rows="2">{{ s.hero_desc }}</textarea>

            <label>Notice Banner</label>
            <input type="text" name="notice_text" value="{{ s.notice_text }}">

            <label>Footer Text</label>
            <input type="text" name="footer_text" value="{{ s.footer_text }}">

            <button type="submit">💾 সেভ করুন</button>
        </form>
    </div>

    <div class="card">
        <h3>🔗 সোশ্যাল / কাস্টম বাটন</h3>
        <form method="POST" action="/admin/add_link">
            <label>Icon (Emoji)</label>
            <input type="text" name="icon" value="🔗" required>

            <label>Button Title</label>
            <input type="text" name="title" placeholder="যেমন: YouTube Channel" required>

            <label>URL</label>
            <input type="url" name="url" placeholder="https://..." required>

            <button type="submit">➕ বাটন যুক্ত করুন</button>
        </form>

        {% for l in links %}
        <div class="item-row">
            <span>{{ l[3] }} <b>{{ l[1] }}</b><br><small style="color:#94a3b8; word-break:break-all;">{{ l[2] }}</small></span>
            <a href="/admin/delete_link/{{ l[0] }}" class="del-btn">Delete</a>
        </div>
        {% endfor %}
    </div>

    <div class="card">
        <h3>📸 গ্যালারি ছবি ম্যানেজমেন্ট</h3>
        <form method="POST" action="/admin/add_photo" enctype="multipart/form-data">
            <label>Caption (Optional)</label>
            <input type="text" name="caption" placeholder="ছবির ক্যাপশন">

            <label>Select Image</label>
            <input type="file" name="photo" accept="image/*" required>

            <button type="submit">📤 ছবি যুক্ত করুন</button>
        </form>

        {% for g in gallery %}
        <div class="item-row">
            <div style="display:flex; align-items:center; gap:10px;">
                <img src="{{ g[2] }}" class="thumb" alt="img">
                <span>{{ g[1] or 'Photo' }}</span>
            </div>
            <a href="/admin/delete_photo/{{ g[0] }}" class="del-btn">Delete</a>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""

# ==================== ROUTES ====================

@app.route('/')
def home():
    return render_template_string(HOME_HTML, s=get_settings(), links=get_links(), gallery=get_gallery())

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        return render_template_string(ADMIN_LOGIN_HTML, error="ভুল পাসওয়ার্ড! আবার চেষ্টা করুন।")
    if not session.get('logged_in'):
        return render_template_string(ADMIN_LOGIN_HTML)
    return render_template_string(ADMIN_DASH_HTML, s=get_settings(), links=get_links(), gallery=get_gallery())

@app.route('/admin/update_settings', methods=['POST'])
def update_settings():
    if not session.get('logged_in'):
        return redirect(url_for('admin'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    for key in ["site_title", "badge_text", "hero_title", "hero_desc", "notice_text", "footer_text"]:
        val = request.form.get(key, "")
        c.execute("UPDATE settings SET value = ? WHERE key = ?", (val, key))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/admin/add_link', methods=['POST'])
def add_link():
    if not session.get('logged_in'):
        return redirect(url_for('admin'))
    icon = request.form.get('icon', '🔗')
    title = request.form.get('title')
    url = request.form.get('url')
    if title and url:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO links (title, url, icon) VALUES (?, ?, ?)", (title, url, icon))
        conn.commit()
        conn.close()
    return redirect(url_for('admin'))

@app.route('/admin/delete_link/<int:link_id>')
def delete_link(link_id):
    if not session.get('logged_in'):
        return redirect(url_for('admin'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM links WHERE id = ?", (link_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/admin/add_photo', methods=['POST'])
def add_photo():
    if not session.get('logged_in'):
        return redirect(url_for('admin'))
    file = request.files.get('photo')
    caption = request.form.get('caption', '')
    if file and file.filename:
        mime = file.mimetype or "image/jpeg"
        b64 = base64.b64encode(file.read()).decode("utf-8")
        data_uri = f"data:{mime};base64,{b64}"
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO gallery (caption, image_data) VALUES (?, ?)", (caption, data_uri))
        conn.commit()
        conn.close()
    return redirect(url_for('admin'))

@app.route('/admin/delete_photo/<int:photo_id>')
def delete_photo(photo_id):
    if not session.get('logged_in'):
        return redirect(url_for('admin'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM gallery WHERE id = ?", (photo_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
