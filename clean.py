import os

def clean_filename(name):
    # Remplacer les doubles backslash ou slash par un seul slash
    name = name.replace('\\\\', '/').replace('\\', '/')
    # Remplacer les espaces multiples par un seul espace
    name = ' '.join(name.split())
    # Supprimer les caractères interdits (exemple simple)
    for char in ['[', ']', '{', '}', '(', ')']:
        name = name.replace(char, '')
    return name.strip()

def clean_directory(base_path):
    for root, dirs, files in os.walk(base_path):
        # Nettoyer noms des dossiers
        for d in dirs:
            old_dir = os.path.join(root, d)
            new_dir_name = clean_filename(d)
            new_dir = os.path.join(root, new_dir_name)
            if old_dir != new_dir:
                print(f'Renaming folder: {old_dir} -> {new_dir}')
                os.rename(old_dir, new_dir)

        # Nettoyer noms des fichiers
        for f in files:
            old_file = os.path.join(root, f)
            new_file_name = clean_filename(f)
            new_file = os.path.join(root, new_file_name)
            if old_file != new_file:
                print(f'Renaming file: {old_file} -> {new_file}')
                os.rename(old_file, new_file)

if __name__ == "__main__":
    path_to_clean = './static/partenaires'  # chemin relatif à adapter
    clean_directory(path_to_clean)
    print("Nettoyage terminé.")

