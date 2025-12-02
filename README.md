# 🌐 SCAI - Système de Gestion de Présence Intelligent

Application Python de reconnaissance faciale pour la gestion automatique des présences, développée avec CustomTkinter et Dlib.

## 📋 Fonctionnalités

- **Inscription des employés** avec capture faciale
- **Reconnaissance faciale en temps réel** via webcam ou IP cam
- **Historique complet** des présences
- **Liste des utilisateurs** inscrits
- **Interface moderne** en mode sombre avec CustomTkinter

## 🛠️ Technologies utilisées

- **Python 3.x**
- **CustomTkinter** - Interface graphique moderne
- **OpenCV** - Traitement vidéo
- **Dlib** - Reconnaissance faciale
- **SQLite** - Base de données locale
- **Pillow** - Manipulation d'images

## 📦 Installation

### 1. Cloner le repository
```bash
git clone https://github.com/votre-username/scai.git
cd scai
```

### 2. Créer un environnement virtuel
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

### 3. Installer les dépendances
```bash
pip install customtkinter opencv-python dlib numpy pillow
```

### 4. Télécharger les modèles Dlib
Téléchargez ces fichiers et placez-les à la racine du projet :
- `shape_predictor_68_face_landmarks.dat`
- `dlib_face_recognition_resnet_model_v1.dat`

Disponibles sur : http://dlib.net/files/

## 🚀 Utilisation

```bash
python main.py
```

### Navigation
- **Accueil** : Page d'introduction
- **Présence** : Reconnaissance faciale en direct
- **Inscription** : Enregistrer un nouvel employé
- **Historique** : Consulter les présences
- **Liste** : Voir tous les utilisateurs inscrits

## 📁 Structure du projet

```
scai/
├── main.py              # Point d'entrée de l'application
├── modules/
│   ├── __init__.py
│   ├── accueil.py       # Page d'accueil
│   ├── inscription.py   # Module d'inscription
│   ├── presence.py      # Reconnaissance faciale
│   ├── historique.py    # Historique des présences
│   └── liste.py         # Liste des utilisateurs
├── assets/              # Images et icônes
├── users.db            # Base de données SQLite (généré automatiquement)
└── README.md
```

## 🎓 Contexte

Projet développé dans le cadre des études à l'**Université ISPM**.

## 📝 License

Ce projet est développé à des fins éducatives.

## 👥 Contributeurs

Développé par l'équipe SCAI

---

**Note** : Les fichiers `.dat` de Dlib ne sont pas inclus dans le repository en raison de leur taille. Veuillez les télécharger séparément.