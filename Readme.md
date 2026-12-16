# API REST de gestion des présences scolaires

**EPSI | APIs REST, Webservices et interopérabilité | Version 1.0.0**

Cette application permet de créer une école, d'y inscrire des étudiants et de consulter la liste des présents ou des absents à l'instant de la demande. Elle calcule une **présence théorique** à partir d'un planning hebdomadaire récurrent. Elle ne collecte aucun pointage réel.

## Démarrage

Depuis la racine du dépôt, dans le dossier contenant `pyproject.toml`, exécuter les commandes suivantes avec [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
uv run fastapi dev schoolapi/main.py
```

Le projet utilise Python 3.10 ou supérieur, sous réserve de la version indiquée dans `pyproject.toml`. La dépendance `fastapi[standard]` fournit les outils nécessaires au lancement. SQLite est intégré à Python.

- [Accueil de l'API](http://127.0.0.1:8000/) pour découvrir le premier lien.
- [Swagger UI](http://127.0.0.1:8000/docs) pour exécuter les requêtes.
- [Schéma OpenAPI](http://127.0.0.1:8000/openapi.json) pour consulter le contrat de l'API.

La première requête qui utilise SQLite initialise automatiquement `schoolapi/school.db`. Aucun script SQL à lancer manuellement.

## Interface REST

Les corps de requête et de réponse utilisent JSON. Dans les chemins, remplacer `{school_id}` par l'identifiant entier positif renvoyé lors de la création de l'école.

| Méthode | Chemin | Opération | Succès |
|---|---|---|---|
| GET | `/` | Découvrir la version et le lien de création d'une école | 200 |
| POST | `/school` | Créer une école | 201 |
| POST | `/school/{school_id}/student` | Inscrire un étudiant avec son planning | 201 |
| GET | `/school/{school_id}/in` | Obtenir le nombre et la liste des présents | 200 |
| GET | `/school/{school_id}/out` | Obtenir le nombre et la liste des absents | 200 |

### Parcours complet dans PowerShell

Laisser le serveur actif et ouvrir un deuxième terminal à la racine du dépôt. Cet exemple suit les liens renvoyés par l'API. Il fonctionne aussi si d'autres écoles existent déjà. Chaque exécution crée une nouvelle école et un étudiant.

```powershell
$base = "http://127.0.0.1:8000"
$accueil = Invoke-RestMethod -Uri "$base/"
$creation = $accueil.resources[0]

$ecole = Invoke-RestMethod -Method $creation.method -Uri ($base + $creation.url) -ContentType "application/json" -Body '{"nom":"EPSI Paris"}'
$ecole | ConvertTo-Json -Depth 5

$inscription = $ecole.resources | Where-Object { $_.uri -eq "student" }
$etudiant = Invoke-RestMethod -Method $inscription.method -Uri ($base + $inscription.url) -ContentType "application/json" -InFile "./student.json"
$etudiant | ConvertTo-Json -Depth 5

foreach ($lien in $ecole.resources | Where-Object { $_.method -eq "GET" }) {
    Write-Output $lien.url
    Invoke-RestMethod -Uri ($base + $lien.url) | ConvertTo-Json -Depth 5
}
```

### Exemple dans Swagger

1. Ouvrir `POST /school`, cliquer sur **Try it out**, saisir `{"nom":"EPSI Paris"}` puis cliquer sur **Execute**.
2. Relever le champ `school_id` dans la réponse.
3. Ouvrir `POST /school/{school_id}/student`. Renseigner l'identifiant dans **Parameters** et copier le contenu de [student.json](student.json) dans **Request body**.
4. Exécuter les deux requêtes GET de présence avec le même identifiant.

Le fichier d'exemple inscrit Lina Martin avec le planning suivant.

```json
{
  "nom": "Martin",
  "prenom": "Lina",
  "planning": [
    {"jour": "lundi", "arrivee": "08:00", "depart": "17:00"},
    {"jour": "mardi", "arrivee": "08:00", "depart": "17:00"},
    {"jour": "mercredi", "arrivee": "08:00", "depart": "17:00"},
    {"jour": "jeudi", "arrivee": "08:00", "depart": "17:00"},
    {"jour": "vendredi", "arrivee": "08:00", "depart": "17:00"},
    {"jour": "samedi", "arrivee": null, "depart": null},
    {"jour": "dimanche", "arrivee": null, "depart": null}
  ]
}
```

## Calcul des présences

L'application mémorise l'heure locale du serveur dès réception de chaque requête. Le serveur doit donc être réglé sur le fuseau horaire de l'école. Le jour de la semaine détermine le créneau à consulter, quel que soit le numéro de la semaine.

Un étudiant est présent lorsque **arrivée ≤ heure de réception < départ**. Les autres étudiants de la même école figurent dans `/out`, y compris ceux sans cours ce jour-là.

| Moment de la demande | Liste contenant Lina | Explication |
|---|---|---|
| Lundi à 07h59 | `/out` | Avant son arrivée |
| Lundi à 08h00 | `/in` | Début du créneau inclus |
| Lundi à 16h59 | `/in` | Créneau en cours |
| Lundi à 17h00 | `/out` | Fin du créneau exclue |
| Samedi à 10h00 | `/out` | Aucun cours prévu |

Les deux listes sont complémentaires à un instant donné. Deux appels successifs peuvent toutefois tomber de part et d'autre d'une heure d'arrivée ou de départ.

## Navigation par liens hypermédia (HATEOAS)

Le tableau `resources` indique les actions disponibles. Chaque lien contient un identifiant `uri`, un chemin `url` généré par FastAPI et une méthode HTTP `method`. Le client peut ainsi passer de la création d'une école à l'inscription ou à la consultation des présences.

Exemple de réponse de `GET /school/1/in` le lundi à 10h00, avec Lina comme seule étudiante de l'école.

```json
{
  "nombre": 1,
  "etudiants": [
    {"student_id": 1, "nom": "Martin", "prenom": "Lina"}
  ],
  "resources": [
    {"uri": "student", "url": "/school/1/student", "method": "POST"},
    {"uri": "in", "url": "/school/1/in", "method": "GET"},
    {"uri": "out", "url": "/school/1/out", "method": "GET"}
  ]
}
```

Une liste vide renvoie le statut 200, avec `nombre` égal à 0, `etudiants` égal à `[]` et les liens de navigation. L'en-tête `Cache-Control: no-store` demande aux clients et aux caches intermédiaires de ne pas conserver les réponses.

## Validation et erreurs

- Les noms et prénoms doivent contenir au moins un caractère après suppression des espaces en début et fin de chaîne.
- Le planning contient exactement sept jours distincts, écrits en français et en minuscules. Leur ordre est libre.
- Chaque jour comporte un seul créneau au format `HH:MM`. Le départ doit être strictement postérieur à l'arrivée, le même jour. Pour une journée sans cours, les deux champs valent `null`.

| Statut | Exemple |
|---|---|
| 404 Not Found | École inexistante, avec la réponse `{"detail":"École introuvable"}` |
| 405 Method Not Allowed | Appel de `GET /school` alors que cette route attend POST |
| 422 Unprocessable Entity | Nom vide, identifiant invalide, jour en double ou horaire incohérent |

## Organisation du code

Les routes transmettent les demandes à `SchoolService`. Le service contrôle l'existence de l'école, utilise les modèles métier pour le calcul des présences et délègue les opérations SQL aux repositories.

| Fichier dans `schoolapi/` | Responsabilité |
|---|---|
| `main.py` | Créer l'application, horodater les requêtes, gérer le cache et traduire l'erreur d'école inconnue en HTTP 404 |
| `routes.py` | Déclarer les cinq routes et construire les réponses HTTP |
| `links.py` | Générer les liens et définir les réponses enrichies |
| `dtomodels.py` | Définir les objets de transfert de données (DTO) et valider les entrées avec Pydantic |
| `models.py` | Représenter les écoles, étudiants et créneaux avec des dataclasses et évaluer la présence |
| `dependencies.py` | Injecter le service et partager une connexion SQLite entre les deux repositories de la requête |
| `service.py` | Coordonner les opérations métier et préparer les données de sortie |
| `repos.py` | Lire et enregistrer les données avec SchoolRepository et StudentRepository |
| `db.py` | Ouvrir et fermer les connexions, initialiser et migrer la base |
| `schema.sql` | Définir les tables, les contraintes et l'index sur l'école des étudiants |

## Stockage SQLite

| Table | Clé primaire | Relation |
|---|---|---|
| `schools` | `school_id` | Une école peut accueillir plusieurs étudiants |
| `students` | `student_id` | `school_id` référence l'école de rattachement |
| `schedules` | `(student_id, jour)` | Chaque ligne décrit un jour pour un étudiant |

La clé composite empêche les doublons de jour pour un même étudiant. L'application vérifie que les sept jours sont présents. L'inscription et l'enregistrement des sept lignes forment une seule transaction. Si une insertion échoue, SQLite annule l'ensemble de l'inscription.

Pour une ancienne base dont les plannings sont stockés en JSON dans `students`, la migration convertit chaque planning en sept lignes tout en conservant les identifiants. Il est conseillé de sauvegarder cette base avant la première ouverture avec la nouvelle version. Le fichier local `school.db` et ses sauvegardes restent hors du dépôt Git.

## Tests automatisés

Depuis la racine du projet, exécuter la commande suivante. Le serveur peut rester arrêté.

```powershell
uv run python -m unittest -v
```

Les tests de [test_api.py](test_api.py) utilisent le client de test FastAPI et une base SQLite temporaire. Ils ne modifient pas les données de `schoolapi/school.db`.

| Test | Vérifications |
|---|---|
| `test_empty_and_unknown` | Distinguer une école vide d'une école inexistante |
| `test_schedule` | Vérifier les bornes horaires, le week-end, la répétition hebdomadaire et la séparation des écoles |
| `test_validation` | Rejeter les noms vides et les plannings invalides |
| `test_navigation` | Suivre les liens depuis l'accueil, inscrire un étudiant dans une deuxième école et vérifier les réponses et le cache |
