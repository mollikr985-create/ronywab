import sqlite3
import os
from flask import Flask, request, redirect, url_for, session, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "rony_mollik_super_secret_key_2026")

DB_NAME = "site_data.db"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASS", "rony1234")  # ডিফল্ট অ্যাডমিন পাসওয়ার্ড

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
    
    # ডিফল্ট সেটিংস
    defaults = {
        "site_title": "Rony Mollik | Official Hub",
        "badge_text": "🚀 Live on Render",
        "hero_title": "স্বাগতম! আমি Rony Mollik",
        "hero_desc": "ওয়েব ডেভেলপমেন্ট, বট এবং ডিজিটাল প্রজেক্টের সব আপডেট ও লিংক নিচে দেওয়া হলো।",
        "notice_text": "📢 নতুন আপডেট: আমাদের অফিসিয়াল টেলিগ্রাম চ্যানেলে জয়েন থাকুন!",
        "footer_text": "Making by Rony Mollik © 2026"
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    # ডিফল্ট বাটন লিংক (যদি টেবিল ফাঁকা থাকে)
    c.execute("SELECT COUNT(*) FROM links")
    if c.fetchone()[0] == 0:
        sample_links = [
            ("Telegram Channel", "https://t.me/rony_xyz", "✈️"),
            ("GitHub Profile", "https://github.com/Rony-Mollik-", "💻"),
            ("Contact Support", "https://t.me/rony_xyz", "💬")
        ]
        c.executemany("INSERT INTO links (title, url, icon) VALUES (?, ?, ?)", sample_links)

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
            background: radial-gradient(circle at top right, #0f172a, #020617);
            color: #f8fafc;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            max-width: 550px;
            width: 100%;
            background: rgba(30, 41, 59, 0.55);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 22px;
            padding: 32px 24px;
            text-align: center;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.6);
        }
        .badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            padding: 5px 15px;
            border-radius: 50px;
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 14px;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }
        h1 {
            font-size: 26px;
            background: linear-gradient(90deg, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        .desc { color: #94a3b8; font-size: 15px; line-height: 1.6; margin-bottom: 20px; }
        .notice {
            background: rgba(234, 179, 8, 0.12);
            border: 1px solid rgba(234, 179, 8, 0.35);
            color: #fde047;
            padding: 10px 14px;
            border-radius: 12px;
            font-size: 14px;
            margin-bottom: 22px;
        }
        .links { display: flex; flex-direction: column; gap: 12px; }
        .link-btn {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            text-decoration: none;
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.25), rgba(79, 70, 229, 0.25));
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: #f1f5f9;
            padding: 14px 18px;
            border-radius: 14px;
            font-weight: 600;
            font-size: 15px;
            transition: all 0.25s ease;
        }
        .link-btn:hover {
            background: linear-gradient(135deg, #0284c7, #4f46e5);
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(2, 132, 199, 0.45);
        }
        .footer {
            margin-top: 26px;
            font-size: 13px;
            color: #64748b;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 1px solid rgba(255,255,255,0.08);
            padding-top: 15px;
        }
        .admin-link { color: #38bdf8; text-decoration: none; font-size: 12px; }
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">{{ s.badge_text }}</span>
        <h1>{{ s.hero_title }}</h1>
        <p class="desc">{{ s.hero_desc }}</p>
        
        {% if s.notice_text %}
        <div class="notice">{{ s.notice_text }}</div>
        {% endif %}

        <div class="links">
            {% for l in links %}
            <a href="{{ l[2] }}" target="_blank" class="link-btn">
                <span>{{ l[3] }}</span>
                <span>{{ l[1] }}</span>
            </a>
            {% endfor %}
        </div>

        <div class="footer">
            <span>{{ s.footer_text }}</span>
            <a href="/admin" class="admin-link">⚙️ Admin</a>
        </div>
    </div>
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
        body { background: #020617; color: #f8fafc; font-family: sans-serif; padding: 20px; max-width: 650px; margin: auto; }
        .card { background: #0f172a; padding: 20px; border-radius: 14px; border: 1px solid #1e293b; margin-bottom: 20px; }
        h2, h3 { color: #38bdf8; margin-top: 0; }
        label { display: block; font-size: 13px; color: #94a3b8; margin-top: 10px; }
        input, textarea { width: 100%; padding: 10px; margin-top: 5px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #fff; box-sizing: border-box; }
        button { padding: 10px 18px; background: #0284c7; color: #fff; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; margin-top: 14px; }
        .del-btn { background: #dc2626; padding: 6px 12px; font-size: 12px; text-decoration: none; color: #fff; border-radius: 6px; }
        .link-item { display: flex; justify-content: space-between; align-items: center; background: #1e293b; padding: 10px 14px; border-radius: 8px; margin-top: 8px; }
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
        <h3>📝 ওয়েবসাইট টেক্সট পরিবর্তন করুন</h3>
        <form method="POST" action="/admin/update_settings">
            <label>Browser Tab Title</label>
            <input type="text" name="site_title" value="{{ s.site_title }}">

            <label>Top Badge Text</label>
            <input type="text" name="badge_text" value="{{ s.badge_text }}">

            <label>Main Heading (Hero Title)</label>
            <input type="text" name="hero_title" value="{{ s.hero_title }}">

            <label>Description</label>
            <textarea name="hero_desc" rows="2">{{ s.hero_desc }}</textarea>

            <label>Notice Banner (ফাঁকা রাখলে হাইড থাকবে)</label>
            <input type="text" name="notice_text" value="{{ s.notice_text }}">

            <label>Footer Text</label>
            <input type="text" name="footer_text" value="{{ s.footer_text }}">

            <button type="submit">💾 সেটিংস সেভ করুন</button>
        </form>
    </div>

    <div class="card">
        <h3>➕ নতুন বাটন যুক্ত করুন</h3>
        <form method="POST" action="/admin/add_link">
            <label>Icon (Emoji)</label>
            <input type="text" name="icon" value="🔥" required>

            <label>Button Name</label>
            <input type="text" name="title" placeholder="যেমন: Join Telegram" required>

            <label>URL / Link</label>
            <input type="url" name="url" placeholder="https://..." required>

            <button type="submit">➕ বাটন যোগ করুন</button>
        </form>

        <h3 style="margin-top:25px;">📋 বর্তমান বাটনসমূহ</h3>
        {% for l in links %}
        <div class="link-item">
            <span>{{ l[3] }} <b>{{ l[1] }}</b> <br><small style="color:#94a3b8;">{{ l[2] }}</small></span>
            <a href="/admin/delete_link/{{ l[0] }}" class="del-btn">Delete</a>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""

# ==================== ROUTES ====================

@app.route('/')
def home():
    return render_template_string(HOME_HTML, s=get_settings(), links=get_links())

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        return render_template_string(ADMIN_LOGIN_HTML, error="ভুল পাসওয়ার্ড! আবার চেষ্টা করুন।")
    
    if not session.get('logged_in'):
        return render_template_string(ADMIN_LOGIN_HTML)
    
    return render_template_string(ADMIN_DASH_HTML, s=get_settings(), links=get_links())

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

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
