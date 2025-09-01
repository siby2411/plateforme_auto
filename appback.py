from flask import Flask
import base64

app = Flask(__name__)
app.config['SECRET_KEY'] = 'votre_cle_secrete_unique_et_complexe'  # Clé secrète sécurisée

@app.template_filter('b64encode')
def b64encode_filter(data):
    if data:
        return base64.b64encode(data).decode('utf-8')
    return ""

from routes import main  # Importer blueprint main une seule fois
app.register_blueprint(main)  # Enregistrer blueprint une seule fois

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5001, debug=True)

