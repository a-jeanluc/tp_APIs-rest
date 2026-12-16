# Présences scolaires avec FastAPI

Copier le contenu de cette archive à côté du pyproject.toml existant (Python 3.10+ avec fastapi[standard]). Ajouter schoolapi/school.db, __pycache__/ et .venv/ au .gitignore. Garder uv.lock sous Git.

## Essai dans Swagger

Lancer `uv run fastapi dev schoolapi/main.py` puis ouvrir http://127.0.0.1:8000/docs.
Pour chaque route, cliquer sur Try it out puis Execute après avoir rempli les champs.

1. POST /school avec `{"nom":"EPSI Paris"}`. Relever le school_id de la réponse (201).
2. POST /school/{school_id}/student avec cet identifiant et le contenu de student.json (201). Répéter avec un autre prénom et des horaires différents.
3. GET /school/{school_id}/in puis GET /school/{school_id}/out (200). Chaque réponse contient nombre et etudiants. Une école vide donne deux listes vides. Une école inconnue donne 404. Une saisie invalide donne 422.

La présence est théorique. Le serveur doit être réglé sur le fuseau de l'école. Chaque jour figure une fois, dans un ordre libre. Les heures sont au format HH:MM. Deux valeurs null indiquent un jour sans cours. Une plage ne traverse pas minuit. À 08:00 Lina est présente le lundi, à 17:00 elle est sortie. Le samedi elle est dans out toute la journée.

## Lecture du code

main.py mémorise l'heure dès réception. routes.py traite HTTP et vérifie l'école. models.py valide les données et définit les réponses. service.py applique la même règle aux deux listes. repos.py exécute les requêtes SQL. db.py ouvre et ferme la connexion SQLite par requête. Le planning est enregistré en JSON avec chaque étudiant dans schoolapi/school.db.

## Vérification

Exécuter `uv run python -m unittest -v`. Les tests utilisent une base temporaire et simulent différentes heures sans changer l'horloge du PC.
