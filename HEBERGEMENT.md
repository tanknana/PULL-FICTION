# Pull Fiction — site et synchronisation (WoW Retail)

Le site affiche les événements à venir de Raid-Helper et le roster public de la guilde Retail **Pull Fiction**, royaume **Archimonde (Europe)**. Il ne contient pas de personnages fictifs. La synchronisation tourne une fois par heure et peut parfois être retardée par GitHub.

## 1. Mettre le site sur GitHub Pages

1. Décompresse `pull-fiction-site.zip`.
2. Importe **tout le contenu** du dossier `pull-fiction-site` dans un dépôt GitHub. Il faut aussi importer le dossier caché `.github`. Sur Mac, `⌘` + `⇧` + `.` affiche les fichiers cachés.
3. Dans le dépôt, ouvre **Settings → Pages** et choisis **GitHub Actions** dans « Build and deployment ».
4. Le lien du site apparaîtra dans **Settings → Pages** après la première publication.

Sur GitHub Free, le dépôt doit généralement être public pour utiliser Pages. Le site, son code et les données publiées (noms de personnages, classes, rangs, événements et listes d’inscrits si Raid-Helper les transmet) seront alors visibles publiquement. Demande à un responsable de guilde avant de publier le roster et les inscriptions.

## 2. Clé Raid-Helper

La clé qui a été partagée précédemment doit être renouvelée par un responsable du serveur Discord Pull Fiction. Ne colle pas la clé dans le site ni dans le chat.

Dans GitHub : **Settings → Secrets and variables → Actions → Secrets → New repository secret**. Ajoute `RH_API_KEY` comme nom et colle la nouvelle clé comme valeur.

## 3. Accès Blizzard Retail au roster

Un responsable crée une application dans le [portail développeur Battle.net](https://develop.battle.net/access/clients) et récupère son **Client ID** et son **Client Secret**. Ces identifiants autorisent le site à lire les informations de guilde accessibles par l’API Blizzard ; ils ne doivent jamais être mis dans un fichier du site ou envoyés dans le chat.

Dans **Settings → Secrets and variables → Actions → Secrets**, crée deux secrets :

- `BLIZZARD_CLIENT_ID` : le Client ID de l’application ;
- `BLIZZARD_CLIENT_SECRET` : le Client Secret de l’application.

Le synchroniseur interroge le roster Retail de Pull Fiction sur Archimonde via l’API officielle Blizzard. Les classes représentées et le nombre de personnages affichés sont calculés à partir de la réponse réelle de cette API.

## 4. Lancer et vérifier

Dans **Actions → Sync Pull Fiction raids → Run workflow**, lance le workflow. Il récupère les événements Raid-Helper et le roster Blizzard, puis republie le site. Vérifie que l’exécution est verte et ouvre le lien indiqué dans **Settings → Pages**. Après configuration, les données seront rafraîchies chaque heure environ.

Si Raid-Helper échoue, vérifie le secret `RH_API_KEY`. Si le roster reste « en attente », vérifie les deux secrets Blizzard et relance le workflow. Aucun identifiant ou personnage de démonstration ne sera affiché.

## Limites actuelles

Le site récupère les prochains événements et, si l’API Raid-Helper les renvoie, les raids passés des 90 derniers jours. Il affiche aussi les personnages/classes/niveaux/rangs/races du roster Blizzard. L’historique des événements ne prouve pas qui était présent ; l’équipement/niveau d’objet et les performances de combat ne sont pas synchronisés.
