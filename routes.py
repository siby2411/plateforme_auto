from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from db import get_connection
from models import Partenaire
import os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime




main = Blueprint('main', __name__)

def convert_date(date_val):
    if date_val is None:
        return None
    if isinstance(date_val, datetime):
        return date_val
    try:
        return datetime.strptime(date_val, '%Y-%m-%d')
    except Exception:
        return date_val

@main.route('/')
def index():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    image_dir = os.path.join(base_dir, 'static', 'partenaires')
    images = []
    if os.path.exists(image_dir):
        images = ['partenaires/' + img for img in os.listdir(image_dir) if img.lower().endswith(('png', 'jpg', 'jpeg', 'gif'))]
    return render_template('index.html', images=images)

@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nom_utilisateur = request.form['nom_utilisateur']
        mot_de_passe = request.form['mot_de_passe']
        role = request.form['role']
        hashed_password = generate_password_hash(mot_de_passe)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM utilisateurs WHERE nom_utilisateur = %s", (nom_utilisateur,))
        if cur.fetchone():
            error = "Nom d'utilisateur déjà utilisé."
            cur.close()
            conn.close()
            return render_template('register.html', error=error)
        cur.execute("INSERT INTO utilisateurs (nom_utilisateur, mot_de_passe, role) VALUES (%s, %s, %s)",
                     (nom_utilisateur, hashed_password, role))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        nom_utilisateur = request.form.get('nom_utilisateur')
        mot_de_passe = request.form.get('mot_de_passe')
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, mot_de_passe, role FROM utilisateurs WHERE nom_utilisateur = %s", (nom_utilisateur,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user and check_password_hash(user[1], mot_de_passe):
            session['user_id'] = user[0]
            session['user_role'] = user[2]
            return redirect(url_for('main.tableau_de_bord'))
        else:
            error = "Nom d'utilisateur ou mot de passe invalide."
    return render_template('login.html', error=error)

@main.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.login'))

@main.route('/admin')
def admin():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nom_utilisateur, role FROM utilisateurs")
    utilisateurs = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('admin.html', utilisateurs=utilisateurs)

@main.route('/clients')
def clients():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nom, email, telephone FROM clients")
    clients = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('clients.html', clients=clients)

@main.route('/ajouter_client', methods=['GET', 'POST'])
def ajouter_client():
    if request.method == 'POST':
        nom = request.form['nom']
        email = request.form['email']
        telephone = request.form['telephone']
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO clients (nom, email, telephone) VALUES (%s, %s, %s)",
                     (nom, email, telephone))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('main.clients'))
    return render_template('ajouter_client.html')

@main.route('/voitures')
def voitures():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication, image
        FROM voitures
    """)
    voitures = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('voitures.html', voitures=voitures)

@main.route('/ajouter_voiture', methods=['GET', 'POST'])
def ajouter_voiture():
    if request.method == 'POST':
        immatriculation = request.form['immatriculation']
        moteur = request.form['moteur']
        boite_vitesse = request.form['boite_vitesse']
        modele = request.form['modele']
        categorie = request.form['categorie']
        date_fabrication = request.form['date_fabrication']
        image_file = request.files['image']
        image_data = image_file.read() if image_file else None
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO voitures (immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication, image)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication, image_data)
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('main.voitures'))
    return render_template('ajouter_voiture.html')

@main.route('/modifier_voiture/<int:id>', methods=['GET', 'POST'])
def modifier_voiture(id):
    conn = get_connection()
    cur = conn.cursor()
    if request.method == 'POST':
        immatriculation = request.form['immatriculation']
        moteur = request.form['moteur']
        boite_vitesse = request.form['boite_vitesse']
        modele = request.form['modele']
        categorie = request.form['categorie']
        date_fabrication = request.form['date_fabrication']
        image_file = request.files.get('image')
        if image_file and image_file.filename != '':
            image_data = image_file.read()
            cur.execute(
                """
                UPDATE voitures SET immatriculation=%s, moteur=%s, boite_vitesse=%s, modele=%s, categorie=%s, date_fabrication=%s, image=%s
                WHERE id=%s
                """,
                (immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication, image_data, id)
            )
        else:
            cur.execute(
                """
                UPDATE voitures SET immatriculation=%s, moteur=%s, boite_vitesse=%s, modele=%s, categorie=%s, date_fabrication=%s
                WHERE id=%s
                """,
                (immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication, id)
            )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('main.voitures'))
    else:
        cur.execute("SELECT immatriculation, moteur, boite_vitesse, modele, categorie, date_fabrication FROM voitures WHERE id=%s", (id,))
        voiture = cur.fetchone()
        cur.close()
        conn.close()
        if voiture:
            return render_template('modifier_voiture.html', voiture=voiture, id=id)
        else:
            return "Voiture non trouvée", 404

@main.route('/locations')
def locations():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, voiture_id, client_id, date_debut, date_fin, montant FROM locations")
    locations = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('locations.html', locations=locations)

@main.route('/paiements')
def paiements():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, location_id, date_paiement, montant, mode_paiement FROM paiements")
    paiements = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('paiements.html', paiements=paiements)

@main.route('/ajouter_paiement', methods=['GET', 'POST'])
def ajouter_paiement():
    if request.method == 'POST':
        location_id = request.form['location_id']
        date_paiement = request.form['date_paiement']
        montant = request.form['montant']
        mode_paiement = request.form['mode_paiement']
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO paiements (location_id, date_paiement, montant, mode_paiement) VALUES (%s, %s, %s, %s)",
                     (location_id, date_paiement, montant, mode_paiement))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('main.paiements'))
    return render_template('ajouter_paiement.html')

@main.route('/ajouter_location', methods=['GET', 'POST'])
def ajouter_location():
    if request.method == 'POST':
        voiture_id = request.form.get('voiture_id')
        client_id = request.form.get('client_id')
        date_debut = request.form.get('date_debut')
        date_fin = request.form.get('date_fin')
        montant = request.form.get('montant')
        errors = []
        if not voiture_id or not client_id or not date_debut or not date_fin or not montant:
            errors.append("Tous les champs sont obligatoires.")
        if date_debut > date_fin:
            errors.append("La date de début doit être avant la date de fin.")
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('ajouter_location.html')
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO locations (voiture_id, client_id, date_debut, date_fin, montant)
            VALUES (%s, %s, %s, %s, %s)
        """, (voiture_id, client_id, date_debut, date_fin, montant))
        conn.commit()
        cur.close()
        conn.close()
        flash("Location ajoutée avec succès.", "success")
        return redirect(url_for('main.tableau_de_bord'))
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, immatriculation FROM voitures")
    voitures = cur.fetchall()
    cur.execute("SELECT id, nom FROM clients")
    clients = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('ajouter_location.html', voitures=voitures, clients=clients)

@main.route('/supprimer_voiture/<int:id>', methods=['GET'])
def supprimer_voiture(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM voitures WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('main.voitures'))

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
IMAGE_ROOT = os.path.join(BASE_DIR, 'static', 'images_voitures')

@main.route('/tableau_de_bord')
def tableau_de_bord():
    role = session.get('user_role')
    if role == 'user':
        return redirect(url_for('main.galerie'))
    return render_template('tableau_de_bord.html')

@main.route('/galerie')
def galerie():
    marques = []
    if os.path.exists(IMAGE_ROOT):
        for marque in os.listdir(IMAGE_ROOT):
            marque_path = os.path.join(IMAGE_ROOT, marque)
            if os.path.isdir(marque_path):
                images = [f'images_voitures/{marque}/{f}' for f in os.listdir(marque_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
                marques.append({'nom': marque, 'images': images})
    return render_template('galerie.html', marques=marques)

@main.route('/liste_voitures')
def liste_voitures():
    voitures = [
        {'modele': 'Peugeot 308', 'marque': 'Peugeot', 'annee': 2022, 'prix': '25,900€', 'statut': 'En vente'},
        {'modele': 'Renault Clio', 'marque': 'Renault', 'annee': 2021, 'prix': '18,500€', 'statut': 'Vendu'},
    ]
    return render_template('liste_voitures.html', voitures=voitures)

@main.route('/liste_locations')
def liste_locations():
    locations = [
        {'client': 'Dupont', 'voiture': 'Peugeot 308', 'date_debut': '2025-07-01', 'date_fin': '2025-07-15', 'montant': '500€', 'statut': 'Active'},
        {'client': 'Martin', 'voiture': 'Renault Clio', 'date_debut': '2025-06-20', 'date_fin': '2025-06-27', 'montant': '300€', 'statut': 'Terminée'},
    ]
    return render_template('liste_locations.html', locations=locations)

@main.route('/etat_ventes_locations')
def etat_ventes_locations():
    labels = ['Janvier', 'Février', 'Mars', 'Avril']
    ventes = [10, 15, 8, 12]
    locations = [5, 7, 10, 9]
    return render_template('etat_ventes_locations.html', labels=labels, ventes=ventes, locations=locations)

# Routes manquantes ajoutées ici
@main.route('/hub')
def hub():
    return render_template('hub.html')

@main.route('/omega1')
def omega1():
    return render_template('omega1.html')
