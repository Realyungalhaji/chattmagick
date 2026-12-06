from flask import Flask, request, redirect, session, g
import sqlite3, os
app = Flask(__name__)
app.secret_key = "chattmagick123"
os.makedirs("static/uploads", exist_ok=True)

def db():
    if 'db' not in g:
        g.db = sqlite3.connect("chattmagick.db")
        g.db.row_factory = sqlite3.Row
    return g.db

def init():
    d=db()
    d.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, username TEXT UNIQUE, password TEXT, bio TEXT DEFAULT '')")
    d.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, user_id INTEGER, caption TEXT, image TEXT)")
    d.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, sender_id INTEGER, receiver_id INTEGER, text TEXT)")
    d.commit()
with app.app_context(): init()

def BASE(title, body, show_nav=False):
    nav = "" if not show_nav else "<div class='nav'><a href='/home'>🏠<br>Home</a><a href='/friends'>👥<br>Friends</a><a href='/post' class='big'>+</a><a href='/inbox'>💬<br>Chats</a><a href='/profile'>👤<br>Profile</a></div>"
    return f"<html><head><meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{background:#f0f2f5;color:#050505;font-family:sans-serif;margin:0;padding:10px;padding-bottom:80px}}input,textarea{{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #ccc;font-size:16px;box-sizing:border-box}}button{{background:#1877F2;color:#fff;padding:12px 15px;border:none;border-radius:10px;font-weight:bold;width:100%;font-size:16px}}img{{width:100%;border-radius:12px}}.card{{background:#fff;padding:12px;border-radius:12px;margin-bottom:12px}}.nav{{position:fixed;bottom:0;left:0;right:0;background:#fff;display:flex;justify-content:space-around;padding:10px 0;border-top:1px solid #ddd}}.nav a{{color:#050505;text-decoration:none;text-align:center;font-size:12px}}.nav a.big{{background:#1877F2;color:#fff;font-size:22px;padding:5px 18px;border-radius:16px;margin-top:-22px}}</style></head><body><h2 style='color:#1877F2'>{title}</h2>{body}{nav}</body></html>"

@app.teardown_appcontext
def close(e):
    d=g.pop('db',None)
    if d: d.close()

@app.route('/')
def index():
    if 'user' in session: return redirect('/home')
    return BASE('ChattMagick', "<div style='text-align:center;padding-top:60px'><h1 style='color:#1877F2;font-size:44px'>ChattMagick</h1><p>Connect and chat with friends.</p><br><a href='/register'><button>Create Account</button></a><br><br><a href='/login'><button style='background:#42b883'>Log In</button></a></div>", show_nav=False)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        try:
            db().execute("INSERT INTO users(name,username,password) VALUES(?,?,?)",(request.form['name'],request.form['username'],request.form['password'])); db().commit(); return redirect('/login')
        except: return BASE('Create Account', "<p>Username taken!</p><a href='/register'><button>Try Again</button></a>", show_nav=False)
    return BASE('Create Account', "<form method='post'><input name='name' placeholder='Full Name' required><input name='username' placeholder='Username' required><input name='password' type='password' placeholder='Password' required><button>Create Account</button></form><br><a href='/login'>Already have account? Log In</a>", show_nav=False)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        u=db().execute("SELECT * FROM users WHERE username=? AND password=?",(request.form['username'],request.form['password'])).fetchone()
        if u:
            session['user']=u['id']; return redirect('/home')
        return BASE('Log In', "<p>Wrong login!</p><a href='/login'><button>Try Again</button></a>", show_nav=False)
    return BASE('Log In', "<form method='post'><input name='username' placeholder='Username' required><input name='password' type='password' placeholder='Password' required><button>Log In</button></form><br><a href='/register'>No account? Create One</a>", show_nav=False)

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')

@app.route('/home')
def home():
    if 'user' not in session: return redirect('/')
    posts=db().execute("SELECT posts.*, users.username, users.name FROM posts JOIN users ON posts.user_id=users.id ORDER BY posts.id DESC").fetchall()
    html="".join([f"<div class='card'><b>{p['name']} @{p['username']}</b><p>{p['caption'] or ''}</p>{'<img src=/static/uploads/'+p['image']+'>' if p['image'] else ''}</div>" for p in posts]) or "<p>No posts yet. Tap + to post!</p>"
    return BASE('🏠 Home', html, show_nav=True)

@app.route('/post', methods=['GET','POST'])
def post():
    if 'user' not in session: return redirect('/')
    if request.method=='POST':
        f=request.files.get('image'); fn=""
        if f and f.filename:
            fn=f.filename; f.save(os.path.join("static/uploads",fn))
        db().execute("INSERT INTO posts(user_id,caption,image) VALUES(?,?,?)",(session['user'],request.form.get('caption',''),fn)); db().commit(); return redirect('/home')
    return BASE('New Post', "<form method='post' enctype='multipart/form-data'><textarea name='caption' placeholder='What is on your mind?'></textarea><input type='file' name='image'><button>Post</button></form>", show_nav=True)

@app.route('/friends')
def friends():
    if 'user' not in session: return redirect('/')
    users=db().execute("SELECT * FROM users WHERE id!=?",(session['user'],)).fetchall()
    html="".join([f"<div class='card' style='display:flex;justify-content:space-between'><b>{u['name']} @{u['username']}</b> <a href='/chat/{u['id']}'>Message</a></div>" for u in users]) or "<p>No other users yet.</p>"
    return BASE('👥 Friends', html, show_nav=True)

@app.route('/inbox')
def inbox():
    if 'user' not in session: return redirect('/')
    users=db().execute("SELECT DISTINCT users.* FROM messages JOIN users ON users.id=messages.receiver_id WHERE messages.sender_id=? UNION SELECT DISTINCT users.* FROM messages JOIN users ON users.id=messages.sender_id WHERE messages.receiver_id=?",(session['user'],session['user'])).fetchall()
    html="".join([f"<a href='/chat/{u['id']}' style='color:#050505;text-decoration:none'><div class='card'>💬 {u['name']} @{u['username']}</div></a>" for u in users]) or "<p>No chats yet. Go to Friends and message someone.</p>"
    return BASE('💬 Chats', html, show_nav=True)

@app.route('/chat/<int:uid>', methods=['GET','POST'])
def chat(uid):
    if 'user' not in session: return redirect('/')
    if request.method=='POST':
        db().execute("INSERT INTO messages(sender_id,receiver_id,text) VALUES(?,?,?)",(session['user'],uid,request.form['text'])); db().commit()
    u=db().execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
    msgs=db().execute("SELECT * FROM messages WHERE (sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?) ORDER BY id",(session['user'],uid,uid,session['user'])).fetchall()
    html="".join([f"<div style='text-align:{'right' if m['sender_id']==session['user'] else 'left'};margin:5px'><span style='background:{'#1877F2;color:#fff' if m['sender_id']==session['user'] else '#e4e6eb'};padding:8px 12px;border-radius:16px;display:inline-block'>{m['text']}</span></div>" for m in msgs])
    return BASE(f"Chat {u['name']}", html+"<form method='post' style='position:fixed;bottom:70px;left:10px;right:10px;display:flex;gap:5px'><input name='text' placeholder='Aa...' required style='flex:1'><button style='width:80px'>Send</button></form>", show_nav=True)

@app.route('/profile', methods=['GET','POST'])
def profile():
    if 'user' not in session: return redirect('/')
    u=db().execute("SELECT * FROM users WHERE id=?",(session['user'],)).fetchone()
    if request.method=='POST':
        db().execute("UPDATE users SET bio=? WHERE id=?",(request.form['bio'],session['user'])); db().commit(); return redirect('/profile')
    posts=db().execute("SELECT * FROM posts WHERE user_id=? ORDER BY id DESC",(session['user'],)).fetchall()
    html=f"<div class='card'><b>{u['name']} @{u['username']}</b><p>{u['bio'] or 'No bio yet'}</p><form method='post'><textarea name='bio' placeholder='Bio...'>{u['bio'] or ''}</textarea><button>Save Bio</button></form></div><br><a href='/logout'><button style='background:#e41e3f'>Log Out</button></a><h3>Your Posts</h3>" + "".join([f"<div class='card'><p>{p['caption'] or ''}</p>{'<img src=/static/uploads/'+p['image']+'>' if p['image'] else ''}</div>" for p in posts])
    return BASE('👤 Profile', html, show_nav=True)

if __name__=='__main__':
    app.run(host='0.0.0.0', port=int(__import__('os').environ.get('PORT', 5000)))
