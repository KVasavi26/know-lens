import os
import re
import sqlite3
from flask import Flask, g, jsonify, request, render_template
def create_app(path=None):
    app = Flask(__name__)
    app.config['DATABASE'] = path or os.environ.get('DATABASE_PATH', 'knowledge.db')
    def db():
        if 'db' not in g:
            g.db = sqlite3.connect(app.config['DATABASE'])
            g.db.row_factory = sqlite3.Row
        return g.db
    @app.teardown_appcontext
    def close(_error):
        connection = g.pop('db', None)
        if connection is not None:
            connection.close()
    with app.app_context():
        db().executescript("""
        CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL);
        CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(title,body);
        """)
    def validated():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return None
        title, body = data.get('title'), data.get('body')
        if not isinstance(title,str) or not isinstance(body,str):
            return None
        title, body = title.strip(), body.strip()
        return (title,body) if 0 < len(title) <= 150 and 0 < len(body) <= 50000 else None
    @app.get('/')
    def home():
        return render_template('index.html')
    @app.get('/api/documents')
    def documents():
        return jsonify([dict(row) for row in db().execute('SELECT * FROM documents ORDER BY id DESC')])
    @app.post('/api/documents')
    def create():
        data = validated()
        if data is None:
            return jsonify(error='Valid title and body required'), 400
        with db():
            cursor = db().execute('INSERT INTO documents(title,body) VALUES (?,?)', data)
            doc_id = cursor.lastrowid
            db().execute('INSERT INTO search_index(rowid,title,body) VALUES (?,?,?)',(doc_id,*data))
        return jsonify(id=doc_id,title=data[0],body=data[1]),201
    @app.put('/api/documents/<int:doc_id>')
    def update(doc_id):
        data = validated()
        if data is None:
            return jsonify(error='Valid title and body required'),400
        with db():
            changed = db().execute('UPDATE documents SET title=?,body=? WHERE id=?',(*data,doc_id)).rowcount
            if not changed:
                return jsonify(error='Document not found'),404
            db().execute('DELETE FROM search_index WHERE rowid=?',(doc_id,))
            db().execute('INSERT INTO search_index(rowid,title,body) VALUES (?,?,?)',(doc_id,*data))
        return jsonify(id=doc_id,title=data[0],body=data[1])
    @app.delete('/api/documents/<int:doc_id>')
    def delete(doc_id):
        with db():
            changed = db().execute('DELETE FROM documents WHERE id=?',(doc_id,)).rowcount
            if not changed:
                return jsonify(error='Document not found'),404
            db().execute('DELETE FROM search_index WHERE rowid=?',(doc_id,))
        return '',204
    @app.get('/api/search')
    def search():
        terms = re.findall(r'\w+',request.args.get('q','')[:300])[:12]
        if not terms:
            return jsonify([])
        query = ' OR '.join('"'+term+'"' for term in terms)
        rows = db().execute("SELECT rowid AS id,title,snippet(search_index,1,'','',' … ',24) AS excerpt FROM search_index WHERE search_index MATCH ? ORDER BY bm25(search_index,3.0,1.0) LIMIT 20",(query,))
        return jsonify([dict(row) for row in rows])
    return app
if __name__ == '__main__':
    create_app().run(host=os.environ.get('HOST','127.0.0.1'),port=5000)

