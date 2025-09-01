from flask import Flask
from routes import main  # Importez le blueprint depuis routes.py

app = Flask(__name__)
app.secret_key = '123' 
app.config['DEBUG'] = True

# Enregistrez le blueprint avec l'application
app.register_blueprint(main)

if __name__ == '__main__':
     app.run(host='0.0.0.0', port=5001, debug=True)



