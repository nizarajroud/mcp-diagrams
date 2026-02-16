# Système CDBAC - Description du Flux d'Exécution

## Vue d'ensemble
Ce document décrit le flux d'exécution complet du système CDBAC à la Banque Nationale du Canada, basé sur l'infrastructure AIX actuelle.

---

## Phase d'Ingestion des Données

### Étape 1 : Transfert Direct de Fichiers
**SIS/OSS → Dossier Input**
- Les fichiers TIF sont transférés directement du système d'opérations SIS/OSS vers le dossier Input sur le serveur AIX
- Il s'agit d'un transfert direct qui contourne le MFT

### Étapes 2a, 2b, 2c : Sources de Données AS400
**Systèmes AS400 → MFT**
- **2a** : Le système Murex envoie des fichiers de données au MFT
- **2b** : Le système Sidecar envoie des fichiers de données au MFT
- **2c** : Le système Reconciliation envoie des fichiers de données au MFT

### Étape 3 : MFT vers Input
**MFT → Dossier Input**
- Le MFT transfère les fichiers reçus des systèmes AS400 vers le dossier Input sur le serveur AIX

---

## Phase d'Orchestration

### Étape 4 : Planification des Tâches
**Control-M → Scripts KSH**
- Le planificateur Control-M déclenche et contrôle l'exécution des scripts KornShell (KSH)
- Control-M gère le timing et les dépendances des traitements batch

---

## Phase de Traitement

### Étape 5a : Chargement des Fichiers TIF
**Dossier Input → TIF Loader**
- Le TIF loader lit les fichiers TIF depuis le dossier Input

### Étape 5b : Exécution des Scripts
**Dossier Input → Scripts KSH**
- Les scripts KSH lisent les fichiers de données depuis le dossier Input

### Étape 6a : Chargement Direct en Base de Données
**TIF Loader → Sybase**
- Le TIF loader charge les données directement dans la base de données Sybase

### Étape 6b : Compilation SQL
**Scripts KSH → SQR/SQT**
- Les scripts KSH exécutent les programmes SQL compilés SQR/SQT

### Étape 6c : Invocation de Procédures
**Scripts KSH → Procédures Stockées**
- Les scripts KSH peuvent invoquer directement les procédures stockées dans la base de données

### Étape 7a : Exécution SQL Directe
**SQR/SQT → Sybase**
- Les programmes SQL compilés SQR/SQT s'exécutent directement sur la base de données Sybase

### Étape 7b : SQL via Procédures Stockées
**SQR/SQT → Procédures Stockées**
- Les programmes SQL compilés SQR/SQT peuvent également s'exécuter via les procédures stockées

### Étapes 8a & 8b : Interaction Base de Données-Procédures
**Sybase ↔ Procédures Stockées** (bidirectionnel)
- **8a** : Sybase invoque les procédures stockées pour la logique métier complexe
- **8b** : Les procédures stockées exécutent des requêtes et mises à jour sur la base Sybase
- Il s'agit d'une relation bidirectionnelle représentée par des lignes pointillées

---

## Phase de Sortie

### Étape 9 : Export des Données
**Sybase → Dossier Output**
- Les données traitées sont extraites de Sybase et écrites dans le dossier Output

### Étape 10 : Préparation du Transfert de Fichiers
**Dossier Output → MFT**
- Les fichiers de sortie sont récupérés par le MFT pour distribution vers les systèmes cibles

---

## Phase de Distribution

### Étape 11a : Grand Livre - SAP
**MFT → SAP GL**
- Les données financières sont envoyées au système SAP Grand Livre

### Étape 11b : Grand Livre - Smart Stream
**MFT → Smart Stream**
- Les données financières sont envoyées au système Smart Stream

### Étape 11c : Entrepôt de Données
**MFT → Data Warehouse**
- Les données traitées sont chargées dans l'entrepôt de données pour le reporting et l'analytique

### Étape 11d : Système Midas
**MFT → Midas**
- Les données sont envoyées au système Midas pour traitement ou reporting additionnel

---

## Composants Clés

### Sources de Données
- **SIS/OSS** : Système d'opérations fournissant les fichiers TIF
- **Systèmes AS400** : Systèmes legacy (Murex, Sidecar, Reconciliation) fournissant les données transactionnelles

### Infrastructure
- **Serveur AIX (0252-CDB4C)** : Serveur de traitement principal exécutant AIX v7.2
- **MFT** : Managed File Transfer pour le transfert sécurisé de fichiers
- **Control-M** : Planificateur de tâches et orchestrateur de workflows

### Composants de Traitement
- **Dossier Input** : Zone de staging pour les fichiers entrants
- **TIF Loader** : Chargeur spécialisé pour le format de fichier TIF
- **Scripts KSH** : Scripts shell pour la transformation de données et l'orchestration
- **SQR/SQT** : Programmes SQL compilés pour le traitement des données
- **Base de Données Sybase** : Base de données centrale pour le stockage et le traitement des données
- **Procédures Stockées** : Procédures de base de données pour la logique métier
- **Dossier Output** : Zone de staging pour les fichiers sortants

### Systèmes Cibles
- **SAP GL** : Système de Grand Livre
- **Smart Stream** : Système de reporting financier
- **Data Warehouse** : Entrepôt de données d'entreprise
- **Midas** : Système de reporting/traitement additionnel

---

## Modèles d'Exécution

### Modèle 1 : Traitement des Fichiers TIF
1. SIS/OSS → Input → TIF Loader → Sybase → Output → MFT → Systèmes Cibles

### Modèle 2 : Traitement des Données AS400 via SQL
1. AS400 → MFT → Input → Scripts KSH → SQR/SQT → Sybase → Output → MFT → Systèmes Cibles

### Modèle 3 : Traitement des Données AS400 via Procédures Stockées
1. AS400 → MFT → Input → Scripts KSH → Procédures Stockées → Sybase → Output → MFT → Systèmes Cibles

### Modèle 4 : Traitement Mixte
1. AS400 → MFT → Input → Scripts KSH → SQR/SQT → Procédures Stockées → Sybase → Output → MFT → Systèmes Cibles

---

## Notes

- Control-M orchestre l'ensemble du workflow de traitement batch
- Plusieurs chemins de traitement peuvent s'exécuter en parallèle ou séquentiellement selon la planification Control-M
- La relation bidirectionnelle entre Sybase et les Procédures Stockées permet un traitement transactionnel complexe
- Le MFT gère à la fois les transferts entrants (depuis AS400) et sortants (vers les systèmes cibles)
- Tout le traitement s'effectue dans l'environnement du serveur AIX pour la transformation des données et l'exécution de la logique métier
