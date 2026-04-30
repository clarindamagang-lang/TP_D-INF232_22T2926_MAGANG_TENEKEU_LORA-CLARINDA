from flask import Flask, request, render_template_string
import sqlite3
from datetime import datetime

app= Flask(__name__)

#creation de la base de donnees
def creer_base_de_donnees():
    connection = sqlite3.connect('enquete.db')
    curseur = connection.cursor()
    curseur.execute('''
                    CREATE TABLE IF NOT EXISTS participants(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom TEXT,
                        age INTEGER,
                        sexe TEXT,
                        profession TEXT,
                        statut TEXT,
                        enfants INTEGER,
                        date_inscription TEXT
                        )
                    ''')
    connection.commit()
    connection.close()
    print("✅BASE DE DONNEES CREEES")

creer_base_de_donnees()

#creation de la page web
FORMULAIRE_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>ÉTUDE SUR LA FAMILLE</title>
    <meta charset="UTF-8">
</head>
<body>
    <h1>📊Étude sociologique📊</h1>
    <p>Statut matrimonial et enfants dans la société</p>

    <form method="POST" action="/soumettre">
        <h3>Ceci est un formulaire de collecte de données sur la situation familiale des enfants dans la société.<br>Merci de remplir le formulaire</h3>
        <label>1. Quel est votre nom?</label><br>
        <input type="text" name="nom" required><br><br>
        <label>2. Quel age avez-vous?</label><br>
        <input type="number" name="age" required><br><br>
        <label>3. Quel est votre sexe?</label><br>
        <select name="sexe">
            <option value="Homme">Homme</option>
            <option value="Femme">Femme</option>
        </select><br><br>
        <label>4. Quel est votre profession?</label><br>
        <input type="text" name="profession" required><br><br>
        <label>5. Quel est votre statut matrimonial?</label><br>
        <select name="statut">
            <option value="Marié(e)">Marié(e)</option>
            <option value="Célibataire">Célibataire</option>
            <option value="Divorcé(e)">Divorcé(e)</option>
            <option value="Veuf/Veuve">Veuf/Veuve</option>
        </select><br><br>
        <label>6. Combien d'enfants avez-vous?</label><br>
        <input type="number" name="enfants" min="0" max="20" required><br><br>
        <button type="submit">Envoyer</button>
        <br><br>
        <a href="/liste">📋 Voir toutes les réponses</a>
        <br><br>
        <a href="/statistiques">📊 Voir les statistiques</a>
    </form>
</body>
</html>
'''
@app.route('/')
def afficher_formulaire():
    return render_template_string(FORMULAIRE_HTML)

@app.route('/soumettre', methods=['POST'])
def sauvegarder_donnees():
    nom = request.form.get('nom')
    age = request.form.get('age')
    sexe = request.form.get('sexe')
    profession = request.form.get('profession')
    statut = request.form.get('statut')
    enfants = request.form.get('enfants')
    date_actuelle = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    connection = sqlite3.connect('enquete.db')
    curseur = connection.cursor()
    curseur.execute('''
            INSERT INTO participants (nom, age, sexe, profession, statut, enfants, date_inscription)
            VALUES (?,?,?,?,?,?,?)
        ''',(nom, age, sexe, profession, statut, enfants, date_actuelle))
    connection.commit()
    connection.close()

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Confirmation</title>
        <meta charset="UTF-8">
    </head>
    <body>
        <h2>✅ Merci {nom} !</h2>
        <p>Vos réponses ont été enregistrées.</p>
        <a href="/">← Retour au formulaire</a>
    </body>
    </html>
    """

@app.route('/liste')
def afficher_liste():
    connection=sqlite3.connect('enquete.db')
    curseur=connection.cursor()
    curseur.execute('SELECT * FROM participants ORDER BY id DESC')
    participants=curseur.fetchall()
    connection.close()
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Liste des participants</title>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial; margin: 20px; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #4CAF50; color: white; }
            .btn { display: inline-block; padding: 10px; background: #4CAF50; color: white; text-decoration: none; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>📋 Liste des participants</h1>
        <a href="/" class="btn">← Retour au formulaire</a>
        
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Nom</th>
                    <th>Âge</th>
                    <th>Sexe</th>
                    <th>Profession</th>
                    <th>Statut matrimonial</th>
                    <th>Enfants</th>
                    <th>Date</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for p in participants:
        html += f"""
                <tr>
                    <td>{p[0]}</td>
                    <td>{p[1]}</td>
                    <td>{p[2]}</td>
                    <td>{p[3]}</td>
                    <td>{p[4]}</td>
                    <td>{p[5]}</td>
                    <td>{p[6]}</td>
                    <td>{p[7]}</td>
                </tr>
        """
    
    html += """
            </tbody>
        </table>
    </body>
    </html>
    """
    
    return html

@app.route('/statistiques')
def afficher_statistiques():
    connection=sqlite3.connect('enquete.db')
    curseur=connection.cursor()
    curseur.execute('SELECT statut, enfants FROM participants')
    participants=curseur.fetchall()
    connection.close()
    
    enfants_total=sum(e for s, e in participants)
    enfants_hors=sum(e for s, e in participants if s in['Célibataire','Divorcé(e)','Veuf/Veuve'])
    if enfants_total > 0:
        pct = (enfants_hors / enfants_total) * 100
    else:
        pct = 0
    return f"""
    <h1>📊Enfants hors foyers📊</h1>
    <div style='font-size:48px; color:red'>{pct:.1f}%</div>
    <p>Soit un total de {enfants_hors} enfants sur {enfants_total} pour notre étude</p>
    <a href='/'>← Retour</a>
    """

if __name__== '__main__':
    app.run()