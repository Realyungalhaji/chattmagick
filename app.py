from flask import Flask, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

def db():
    con = sqlite3.connect('users.db')
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    return con

def BASE(title, content, show_nav=True):
    nav = "" if not show_nav else "<div class='nav'><a href='/feed'>🏠<br>Home</a><a href='/friends'>👥<br>Friends</a><a href='/feed' class='plus'>＋</a><a href='/inbox'>💬<br>Chats</a><a href='/profile'>👤<br>Profile</a></div>"
    return f"""<html><head><title>{title}</title><meta name='viewport' content='width=device-width,initial-scale=1'><style>
    body{{font-family:Arial;margin:0;background:#f0f2f5;padding-bottom:80px}}
    .header{{background:#1877f2;color:white;padding:15px;text-align:center;font-size:24px;font-weight:bold}}
    .container{{padding:15px}}
    .card{{background:white;padding:20px;border-radius:10px;margin-bottom:15px;box-shadow:0 1px 3px rgba(0,0,0,.1)}}
    input,textarea{{width:100%;padding:12px;margin:8px 0;border:1px solid #ddd;border-radius:6px;box-sizing:border-box}}
    button,.btn{{background:#1877f2;color:white;border:none;padding:12px 20px;border-radius:6px;cursor:pointer;text-decoration:none;display:inline-block}}
    .nav{{position:fixed;bottom:0;left:0;right:0;background:white;display:flex;justify-content:space-around;align-items:center;padding:10px 0;box-shadow:0 -2px 10px rgba(0,0,0,.1);z-index:100}}
    .nav a{{color:#555;text-decoration:none;font-size:12px;text-align:center}}
    .nav .plus{{background:#1877f2;color:white;width:50px;height:50px;border-radius:50%;font-size:28px;line-height:50px;margin-top:-25px;box-shadow:0 2px 8px rgba(0,0,0,.2)}}
    </style></head><body>
    <div class='header'>ChattMagick</div>
    <div class='container'>{content}</div>
    {nav}
    </body></html>"""

@app.route('/')
def index():
    if 'user_id' in session: return redirect('/feed')
    content = "<div class='card'><h2>Welcome to ChattMagick</h2><p>Connect with friends</p><br><a href='/register' class='btn'>Create Account</a><br><br><a href='/login' class='btn'>Login</a></div>"
    return BASE('Welcome', content, show_nav=False)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        con = db()
        con.execute("INSERT INTO users (username,password) VALUES (?,?)", (u,p))
        con.commit()
        return redirect('/login')
    content = "<div class='card'><h2>Register</h2><form method='POST'><input name='username' placeholder='Username' required><input name='password' type='password' placeholder='Password' required><button type='submit'>Register</button></form><p>Already have account? <a href='/login'>Login</a></p></div>"
    return BASE('Register', content, show_nav=False)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        con = db()
        user = con.execute("SELECT id FROM users WHERE username=? AND password=?", (u,p)).fetchone()
        if user:
            session['user_id'] = user[0]
            return redirect('/feed')
        return "Wrong login <a href='/login'>Try again</a>"
    content = "<div class='card'><h2>Login</h2><form method='POST'><input name='username' placeholder='Username' required><input name='password' type='password' placeholder='Password' required><button type='submit'>Login</button></form><p>No account? <a href='/register'>Register</a></p></div>"
    return BASE('Login', content, show_nav=False)

@app.route('/feed')
def feed():
    if 'user_id' not in session: return redirect('/login')
    content = "<div class='card'><textarea placeholder=\"What's on your mind?\"></textarea><button>Post</button></div><div class='card'><b>YuNg Alhaji</b><p>Welcome to ChattMagick feed!</p></div>"
    return BASE('Home', content)

@app.route('/friends')
def friends():
    if 'user_id' not in session: return redirect('/login')
    return BASE('Friends', "<div class='card'><h2>Friends</h2><p>No friends yet.</p></div>")

@app.route('/inbox')
def inbox():
    if 'user_id' not in session: return redirect('/login')
    return BASE('Chats', "<div class='card'><h2>Chats</h2><p>No messages yet.</p></div>")

@app.route('/profile')
def profile():
    if 'user_id' not in session: return redirect('/login')
    return BASE('Profile', "<div class='card'><h2>My Profile</h2><p>Welcome!</p><br><a href='/logout' class='btn'>Logout</a></div>")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
