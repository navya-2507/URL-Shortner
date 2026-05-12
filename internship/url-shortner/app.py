from flask import Flask, request, redirect, render_template
import sqlite3
import random
import string

app = Flask(__name__)

# Create Database
conn = sqlite3.connect('urls.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS urls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    short_code TEXT UNIQUE,
    long_url TEXT NOT NULL,
    clicks INTEGER DEFAULT 0
)
''')

conn.commit()
conn.close()


# Generate Random Short Code
def generate_short_code():

    characters = string.ascii_letters + string.digits

    return ''.join(
        random.choice(characters)
        for _ in range(6)
    )


# Home Route
@app.route('/')
def home():

    conn = sqlite3.connect('urls.db')
    c = conn.cursor()

    c.execute(
        'SELECT * FROM urls ORDER BY id DESC'
    )

    urls = c.fetchall()

    conn.close()

    return render_template(
        'index.html',
        urls=urls
    )


# Shorten URL
@app.route('/shorten', methods=['POST'])
def shorten_url():

    long_url = request.form['long_url']

    custom_code = request.form.get('custom_code')

    # Custom Alias
    if custom_code:
        short_code = custom_code
    else:
        short_code = generate_short_code()

    conn = sqlite3.connect('urls.db')
    c = conn.cursor()

    try:

        c.execute(
            '''
            INSERT INTO urls
            (short_code, long_url)
            VALUES (?, ?)
            ''',
            (short_code, long_url)
        )

        conn.commit()

    except:

        conn.close()

        return "Short code already exists!"

    conn.close()

    return redirect('/')


# Redirect Route + Click Counter
@app.route('/<short_code>')
def redirect_url(short_code):

    conn = sqlite3.connect('urls.db')
    c = conn.cursor()

    c.execute(
        '''
        SELECT long_url, clicks
        FROM urls
        WHERE short_code=?
        ''',
        (short_code,)
    )

    result = c.fetchone()

    if result:

        long_url = result[0]

        clicks = result[1] + 1

        # Update Click Count
        c.execute(
            '''
            UPDATE urls
            SET clicks=?
            WHERE short_code=?
            ''',
            (clicks, short_code)
        )

        conn.commit()

        conn.close()

        return redirect(long_url)

    conn.close()

    return "URL not found"


# Delete URL
@app.route('/delete/<int:id>')
def delete_url(id):

    conn = sqlite3.connect('urls.db')
    c = conn.cursor()

    c.execute(
        'DELETE FROM urls WHERE id=?',
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect('/')


if __name__ == '__main__':
   app.run(host="0.0.0.0", port=5000)