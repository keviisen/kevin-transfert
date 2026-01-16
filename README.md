# FinTech Transfer

Une application web professionnelle pour recevoir de l'argent avec un parcours utilisateur dynamique.

## 🚀 Déploiement 24/7 gratuit

### Railway (Recommandé - Support Python natif)

1. **Créer un compte** sur [railway.app](https://railway.app)
2. **Installer Railway CLI** :
   ```bash
   npm install -g @railway/cli
   ```
3. **Se connecter** :
   ```bash
   railway login
   ```
4. **Déployer** :
   ```bash
   cd "c:\Users\kevin.kamguem\Desktop\projet appli test"
   railway init
   railway up
   ```
5. **Obtenir l'URL publique** :
   ```bash
   railway domain
   ```

### Render (Alternative gratuite)

1. **Créer un compte** sur [render.com](https://render.com)
2. **Connecter votre GitHub** et créer un nouveau service "Web Service"
3. **Sélectionner le repo** et configurer :
   - Runtime : Python 3
   - Build Command : `pip install -r requirements.txt`
   - Start Command : `python server.py`

## 📊 Accès aux données

- **Application** : `https://votre-domaine.railway.app`
- **Dashboard Admin** : `https://votre-domaine.railway.app/admin.html`

## 🗄️ Base de données

La base de données SQLite est créée automatiquement. Pour la production, considérez :
- **Supabase** (PostgreSQL gratuit)
- **PlanetScale** (MySQL gratuit)
- **Railway Database** (inclus avec Railway Pro)

## Fonctionnalités

- Calcul automatique des frais (2.5%)
- Sélection de pays avec modes adaptés
- Formulaire dynamique selon le mode choisi
- Interface moderne et responsive
- Suivi complet des visiteurs et transactions

## Architecture

- Frontend : HTML/CSS/JS vanilla
- Backend : Python avec SQLite
- Analytics : Suivi automatique des événements
- Intégrer une passerelle de paiement réelle (Stripe, PayPal)
- Ajouter l'authentification utilisateur
- Implémenter la sécurité (HTTPS, validation des données)
- Ajouter des tests unitaires et d'intégration