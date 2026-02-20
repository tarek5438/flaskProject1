from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

x = sqlite3.connect('messages.db')
c = x.cursor()

# Table for messages.
c.execute(''' create table if not exists msg (
          id integer primary key autoincrement,
          name text not null,
          email text not null,
          message text not null
          )
''')

# Table for users(login).

c.execute(''' create table if not exists user (
          id integer primary key autoincrement,
          username text not null unique,
          password text not null
          )

''')


x.commit()
x.close()

my_app = Flask(__name__)
my_app.secret_key = '6549894168sghews'

@my_app.route("/")     
def home():
    if 'user' not in session:
        return redirect('/login')
    else:
        u = session.get('user')
    return render_template("index.html", user = u)

@my_app.route('/about')
def about():
    if 'user' not in session:
        return redirect('/login')
    return render_template("about.html")

@my_app.route('/contact', methods=['GET', 'POST'])
def contact():
    if 'user' not in session:
        return redirect('/login')
    if request.method == 'POST':
        n = request.form['username']
        e = request.form['email']
        m = request.form['message']
        x = sqlite3.connect('messages.db')
        c = x.cursor()
        c.execute(f'insert into msg (name, email, message) values ("{n}", "{e}", "{m}")')
        x.commit()
        x.close()
        return render_template('thankyou.html', name=n)
    return render_template('contact.html')

@my_app.route('/messages')
def messages():
    if 'user' not in session:
        return redirect('/login')
    x = sqlite3.connect('messages.db')
    c = x.cursor()
    c.execute('select * from msg')
    all_data = c.fetchall()
    x.close()

    return render_template('messages.html', data = all_data)

# Delete One Message.
@my_app.route('/delete/<int:msg_id>', methods=['POST'])
def delete_message(msg_id):
    x = sqlite3.connect('messages.db')
    c = x.cursor()
    c.execute(f'delete from msg where id = {msg_id}')
    x.commit()
    x.close()

    return redirect(url_for('messages'))

# Delete All Messages.
@my_app.route('/delete_all', methods=['POST'])
def delete_all():
    x = sqlite3.connect('messages.db')
    c = x.cursor()
    c.execute('delete from msg')
    x.commit()
    x.close()
    return redirect(url_for('messages'))

@my_app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        x = sqlite3.connect('messages.db')
        c = x.cursor()
        c.execute(f'insert into user (username, password) values ("{u}", "{p}")')
        x.commit()
        x.close()
        return redirect('/login')
    return render_template('register.html')

@my_app.route('/login', methods=["GET", 'POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        x = sqlite3.connect('messages.db')
        c = x.cursor()
        c.execute(f'select * from user where username == "{u}" and password == "{p}"')
        user = c.fetchone()
        if user:
            session['user'] = u      # session {'user': 'omar'}
            return redirect('/')
        else:
            return 'invalid username or password'
    return render_template('login.html')    

@my_app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')



if __name__=='__main__':
    my_app.run(debug=True, port=5001)