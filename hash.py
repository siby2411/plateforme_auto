from werkzeug.security import generate_password_hash
import psycopg2
from config import Config

def hash_passwords():
    conn = psycopg2.connect(
        dbname=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        host=Config.DB_HOST,
        port=Config.DB_PORT
    )
    cur = conn.cursor()
    
    # Sélectionner les utilisateurs avec mot de passe en clair (ex: longueur courte ou exempt de $)
    cur.execute("SELECT id, nom_utilisateur, mot_de_passe FROM utilisateurs")
    users = cur.fetchall()

    for user in users:
        id, nom_utilisateur, mot_de_passe = user
        # Si le mot_de_passe ne commence pas par un des préfixes de hash usuels (ex: pbkdf2, scrypt, bcrypt)
        if not mot_de_passe.startswith(('pbkdf2:', 'scrypt:', 'bcrypt:')):
            hashed = generate_password_hash(mot_de_passe)
            cur.execute("UPDATE utilisateurs SET mot_de_passe=%s WHERE id=%s", (hashed, id))
            print(f"Mot de passe hashé pour l'utilisateur {nom_utilisateur}")

    conn.commit()
    cur.close()
    conn.close()

if __name__ == '__main__':
    hash_passwords()

