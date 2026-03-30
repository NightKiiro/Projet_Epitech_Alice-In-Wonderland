# 📚 Alice's Adventure In Wonderland – De texte brut à la compréhension littéraire

## 🎯 Présentation du projet

**Alice's Adventure In Wonderland** est un moteur NLP léger appliqué à des livres du **Project Gutenberg**.  
Son objectif est de transformer des œuvres longues en **cartes de lecture structurées (“book cards”)**, permettant aux éditeurs, lecteurs ou analystes de comprendre rapidement l’essence d’un livre sans le lire intégralement.

Le projet repose sur plusieurs briques NLP indépendantes, combinées dans un pipeline global :

- Analyse de la richesse lexicale
- Extraction de thématiques
- Détection d’entités nommées (personnages & lieux)
- Résumé automatique
- Recommandation de livres similaires

Le tout est accessible via une interface **CLI simple et rapide**.

---

## 📁 Structure du Projet
.  
├── Alice_in_Wonderland_project.pdf  
├── bookworm.py  
├── docs  
│   ├── card_pipeline.md  
│   ├── entities_pipeline.md  
│   ├── lexdiv_pipeline.md  
│   ├── similar_pipeline.md  
│   ├── summarize_pipeline.md  
│   └── topics_pipeline.md  
├── README.md  
├── requirements.txt  
├── src  
│   ├── card.py  
│   ├── entities.py  
│   ├── lexdiv.py  
│   ├── similar.py  
│   ├── summarize.py  
│   └── topics.py  
└── tools.py  


---

## 🚀 Installation et Lancement

### 🔧 Prérequis

- Python
- pip

---

### 📥 Installation

```bash
git clone git@github.com:EpitechBachelorPromo2028/B-AIA-200-MAR-2-1-aliceinwonderland-1.git
cd bookworm
```
---

### 🧪 Environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
``

### 📦 Dépendances

pip install -r requirements.txt
python -m spacy download en_core_web_sm

---

## ⚡ Utilisation CLI

Le script principal est :
```bash
python bookworm.py <commande> <ID>
```
---

## 🛠 Technologies Utilisées

- **Python** : langage principal du projet  
- **spaCy** : reconnaissance d’entités nommées (NER)  
- **scikit-learn** : TF-IDF et similarité cosinus  
- **numpy** : calculs numériques (scoring, vecteurs)  
- **re (regex)** : nettoyage et traitement du texte  
- **collections (Counter)** : comptage des fréquences de mots  
- **json / os** : gestion du cache et des fichiers

### Gestion de projet

- Git - Version control
- GitHub - Hébergement et collaboration

---

## 📊 Résultats Clés

- Génération rapide de cartes de livres
- Pipeline modulaire et réutilisable
- Réduction du temps de lecture pour analyse

---

## 👥 Contributeurs

Ce projet a été développé dans le cadre du projet NextBuy à EPITECH par une équipe composée de REGNIER Alexia, PHILLIPON Lorenzo, RUYSSEN Loïc.
