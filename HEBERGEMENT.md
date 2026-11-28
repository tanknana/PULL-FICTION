# Pull Fiction — publier et relier Raid-Helper

Le dossier contient le site, un synchroniseur automatique et un calendrier de données. Le site est personnalisé pour Pull Fiction, Hyjal, Europe. Les personnages et statistiques du roster sont encore fictifs ; seuls les événements Raid-Helper sont prévus pour la synchronisation automatique.

## 1. Créer l’hébergement gratuit

Je recommande GitHub Pages. Avec GitHub Free, le dépôt doit être public ; le site, le code et le fichier `raids.json` seront donc visibles par tous. Les noms et inscriptions des événements affichés sur le site seront publics eux aussi.

1. Un responsable crée un dépôt GitHub public, par exemple `pull-fiction`.
2. Il décompresse le ZIP puis importe **tout le contenu du dossier** dans le dépôt, y compris `.github/workflows/sync-raids.yml`. Sur Mac, `⌘` + `⇧` + `.` affiche les dossiers cachés dans la fenêtre de sélection.
3. Dans **Settings → Pages**, sous **Build and deployment → Source**, choisir **GitHub Actions**.

GitHub affichera l’adresse du site dans cette page. GitHub Pages est disponible sur les dépôts publics avec l’offre GitHub Free.

## 2. Ajouter la clé Raid-Helper en secret

La clé envoyée précédemment dans le chat doit d’abord être renouvelée dans Discord. Demande à un responsable d’utiliser `/apikey` avec Raid-Helper dans le serveur Pull Fiction et de renouveler la clé.

Dans le dépôt GitHub :

1. Ouvrir **Settings → Secrets and variables → Actions**.
2. Choisir l’onglet **Secrets**, puis **New repository secret**.
3. Dans **Name**, écrire exactement `RH_API_KEY`.
4. Coller la nouvelle clé dans **Secret**, puis enregistrer.

Ne mets jamais la clé dans un fichier du site, dans `raids.json`, ou dans le code. Ne la partage pas dans le chat. Le synchroniseur lit uniquement le secret `RH_API_KEY` pendant son exécution.

## 3. Lancer la première synchronisation

Dans GitHub, ouvrir **Actions → Sync Pull Fiction raids → Run workflow**. Le résultat se trouve dans la dernière exécution. Une exécution automatique est ensuite prévue chaque heure. Les tâches programmées de GitHub peuvent parfois être retardées ; ce n’est pas une mise à jour instantanée.

Le calendrier de la page lit `raids.json`. Le synchroniseur utilise l’API v4 de Raid-Helper pour le serveur fourni (`1469765538740830270`) et publie le site ainsi que le calendrier actualisé après chaque synchronisation. Si Raid-Helper change sa route API, le journal indiquera l’erreur sans afficher la clé. La route peut alors être fournie dans **Settings → Secrets and variables → Actions → Variables** avec le nom `RH_EVENTS_URL` et l’adresse contenant `{server_id}` à la place de l’identifiant.

## Ce qui n’est pas encore synchronisé

Les inscriptions et dates des événements sont le premier branchement. Les statistiques de présence, l’équipement, les classes et les personnages du tableau ne sont pas encore alimentés automatiquement ; remplace ou supprime les exemples avant de partager le site comme s’il contenait les vraies données.
