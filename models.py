from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'utilisateurs'
    id = db.Column(db.Integer, primary_key=True)
    nom_utilisateur = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    def __init__(self, nom_utilisateur, mot_de_passe, role):
        self.nom_utilisateur = nom_utilisateur
        self.set_password(mot_de_passe)
        self.role = role

    def set_password(self, mot_de_passe):
        self.password_hash = generate_password_hash(mot_de_passe)

    def verify_password(self, mot_de_passe):
        return check_password_hash(self.password_hash, mot_de_passe)

class Partenaire(db.Model):
    __tablename__ = 'partenaires'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False, unique=True)
    logo = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    telephone = db.Column(db.String(30))
    email = db.Column(db.String(100))
    voitures = db.relationship('Voiture', backref='partenaire', lazy=True)

class Client(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(20))

class Voiture(db.Model):
    __tablename__ = 'voitures'
    id = db.Column(db.Integer, primary_key=True)
    immatriculation = db.Column(db.String(20))
    moteur = db.Column(db.String(100))
    boite_vitesse = db.Column(db.String(100))
    modele = db.Column(db.String(100))
    categorie = db.Column(db.String(100))
    date_fabrication = db.Column(db.Date)
    image = db.Column(db.LargeBinary)
    partenaire_id = db.Column(db.Integer, db.ForeignKey('partenaires.id'))

class Location(db.Model):
    __tablename__ = 'locations'
    id = db.Column(db.Integer, primary_key=True)
    voiture_id = db.Column(db.Integer, db.ForeignKey('voitures.id'), nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    date_debut = db.Column(db.Date)
    date_fin = db.Column(db.Date)
    montant = db.Column(db.Float)

class Paiement(db.Model):
    __tablename__ = 'paiements'
    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    date_paiement = db.Column(db.Date)
    montant = db.Column(db.Float)
    mode_paiement = db.Column(db.String(100))

