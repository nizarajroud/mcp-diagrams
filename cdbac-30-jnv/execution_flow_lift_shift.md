# Architecture AWS Lift & Shift - Flux d'Exécution

## Vue d'ensemble
Ce document décrit le flux d'exécution complet de l'architecture AWS Lift & Shift pour le système CDBAC à la Banque Nationale du Canada. Cette approche réplique l'infrastructure actuelle AIX/Sybase sur AWS EC2 avec des changements minimaux.

---

## Phase d'Ingestion des Données

### Étape 1 : Transfert SIS/OSS vers DX
**SIS/OSS → Direct Connect (DX)**
- Les fichiers TIF du système SIS/OSS sont transférés via AWS Direct Connect

### Étape 2 : DX vers Input Folder
**DX → Input Folder (EC2)**
- Direct Connect achemine les fichiers TIF vers le dossier Input sur l'instance EC2

### Étapes 3a, 3b, 3c : Sources AS400 vers MFT
**Systèmes AS400 → MFT On-Premise**
- **3a** : Murex envoie ses fichiers vers la plateforme MFT on-premise
- **3b** : Sidecar envoie ses fichiers vers la plateforme MFT on-premise
- **3c** : Reconciliation envoie ses fichiers vers la plateforme MFT on-premise

### Étape 4 : MFT vers DX
**MFT On-Premise → Direct Connect**
- La plateforme MFT transfère les fichiers AS400 via Direct Connect

### Étape 5 : DX vers Input Folder
**DX → Input Folder (EC2)**
- Les fichiers AS400 arrivent dans le dossier Input sur l'instance EC2

---

## Phase d'Orchestration

### Étape 6 : Déclenchement des Scripts
**Control-M → KSH Scripts**
- Control-M (on-premise) déclenche l'exécution des scripts KornShell sur l'instance EC2
- Control-M gère la planification et les dépendances des traitements batch

---

## Phase de Traitement

### Étape 7a : Chargement TIF
**Input Folder → TIF Loader**
- Le TIF Loader lit les fichiers TIF depuis le dossier Input

### Étape 7b : Lecture par Scripts KSH
**Input Folder → KSH Scripts**
- Les scripts KSH lisent les fichiers de données depuis le dossier Input

### Étape 8a : Chargement Direct en Base
**TIF Loader → Sybase ASE**
- Le TIF Loader charge les données directement dans la base Sybase ASE

### Étape 8b : Exécution SQR/SQT
**KSH Scripts → SQR/SQT**
- Les scripts KSH exécutent les programmes SQL compilés SQR/SQT

### Étape 8c : Invocation de Procédures
**KSH Scripts → Stored Procedures**
- Les scripts KSH peuvent invoquer directement les procédures stockées

### Étape 9a : Exécution SQL Directe
**SQR/SQT → Sybase ASE**
- Les programmes SQR/SQT exécutent des requêtes directement sur Sybase ASE

### Étape 9b : SQL via Procédures Stockées
**SQR/SQT → Stored Procedures**
- Les programmes SQR/SQT peuvent également s'exécuter via les procédures stockées

### Étapes 10a & 10b : Interaction Base-Procédures
**Sybase ASE ↔ Stored Procedures** (bidirectionnel)
- **10a** : Sybase ASE invoque les procédures stockées pour la logique métier complexe
- **10b** : Les procédures stockées exécutent des requêtes et mises à jour sur Sybase ASE
- Relation bidirectionnelle représentée par des lignes pointillées

---

## Phase de Sortie

### Étape 11 : Export des Données
**Sybase ASE → Output Folder**
- Les données traitées sont extraites de Sybase ASE et écrites dans le dossier Output

### Étape 12 : Préparation du Transfert
**Output Folder → MFT On-Premise**
- Les fichiers de sortie sont transférés vers la plateforme MFT on-premise via Direct Connect

---

## Phase de Distribution

### Étape 13a : Distribution vers SAP GL
**MFT → SAP GL**
- Envoi des données financières vers SAP Grand Livre

### Étape 13b : Distribution vers Smart Stream
**MFT → Smart Stream**
- Envoi des données financières vers Smart Stream

### Étape 13c : Distribution vers Data Warehouse
**MFT → Data Warehouse**
- Chargement des données dans l'entrepôt de données

### Étape 13d : Distribution vers Midas
**MFT → Midas**
- Envoi des données vers le système Midas

---

## Composants Clés

### Sources de Données
- **SIS/OSS** : Système d'opérations fournissant les fichiers TIF
- **Systèmes AS400** : Systèmes legacy (Murex, Sidecar, Reconciliation)

### Connectivité
- **AWS Direct Connect (DX)** : Connexion réseau dédiée on-premises vers AWS (1 Gbps)
- **MFT On-Premise** : Plateforme Managed File Transfer existante (inchangée)

### Infrastructure AWS

**VPC**
- **Public Subnet** : Contient NAT Gateway pour accès internet sortant
- **Private Subnet** : Contient l'instance EC2 (isolation réseau)

**EC2 Instance (Private Subnet)**
- **Type** : c6i.2xlarge (8 vCPUs, 16 GiB RAM)
- **OS** : RHEL 8 ou Amazon Linux 2023
- **Stockage** : EBS gp3 (550 GB total)

### Composants Applicatifs (sur EC2)

**Ingestion**
- **Input Folder** : Réception des fichiers depuis on-premise

**Traitement**
- **TIF Loader** : Chargeur spécialisé pour fichiers TIF
- **KSH Scripts** : 150 scripts KornShell (migrés depuis AIX)
- **SQR/SQT** : Programmes SQL compilés

**Base de Données**
- **Sybase ASE 16.0 SP2** : Base de données (identique à la version actuelle)
- **Stored Procedures** : Procédures stockées pour logique métier

**Sortie**
- **Output Folder** : Stockage des fichiers traités avant distribution

### Orchestration
- **Control-M** : Planificateur de jobs (reste on-premise, déclenche jobs sur EC2 via SSH/API)

### Monitoring et Backup
- **CloudWatch** : Monitoring, logs et métriques AWS
- **AWS Backup** : Snapshots EBS quotidiens (rétention 30 jours)

### Systèmes Cibles (On-Premise)
- **SAP GL** : Système de Grand Livre SAP
- **Smart Stream** : Système de reporting financier
- **Data Warehouse** : Entrepôt de données d'entreprise
- **Midas** : Système de reporting additionnel

---

## Modèles d'Exécution

### Modèle 1 : Traitement Fichiers TIF
1. SIS/OSS → DX → Input → TIF Loader → Sybase ASE → Output → MFT → Cibles

### Modèle 2 : Traitement AS400 via SQR/SQT
1. AS400 → MFT → DX → Input → KSH Scripts → SQR/SQT → Sybase ASE → Output → MFT → Cibles

### Modèle 3 : Traitement via Procédures Stockées
1. AS400 → MFT → DX → Input → KSH Scripts → Stored Procedures → Sybase ASE → Output → MFT → Cibles

### Modèle 4 : Traitement Mixte
1. AS400 → MFT → DX → Input → KSH Scripts → SQR/SQT → Stored Procedures → Sybase ASE → Output → MFT → Cibles

---

## Caractéristiques de l'Approche Lift & Shift

### Changements Minimaux

✅ **Aucun changement applicatif**
- Scripts KSH identiques (150 scripts)
- Programmes SQR/SQT identiques
- TIF Loader inchangé

✅ **Aucun changement base de données**
- Sybase ASE 16.0 SP2 (version identique)
- Stored procedures identiques
- Schéma de base inchangé

✅ **Aucun changement flux de données**
- Control-M reste on-premise
- MFT reste on-premise
- Systèmes cibles inchangés

✅ **Migration OS uniquement**
- AIX 7.2 → RHEL 8 / Amazon Linux 2023
- Validation compatibilité scripts nécessaire

### Infrastructure AWS

**Réseau**
- VPC avec subnets public/privé
- Direct Connect pour connectivité on-premise
- Security Groups pour isolation réseau

**Compute**
- EC2 c6i.2xlarge pour application
- EC2 r6i.2xlarge pour Sybase (si séparé)
- Haute disponibilité : Instance standby en AZ-2

**Stockage**
- EBS gp3 pour fichiers applicatifs
- EBS io2 pour base de données (haute performance)
- Snapshots quotidiens via AWS Backup

**Services AWS Minimaux**
- CloudWatch : Monitoring et logs
- AWS Backup : Snapshots EBS
- Systems Manager : Accès instances (Session Manager)

---

## Avantages de l'Approche Lift & Shift

### Migration Rapide
- **Durée** : 2-3 mois (vs 6-12 mois pour refactoring)
- **Risque réduit** : Pas de changements applicatifs
- **Tests simplifiés** : Validation fonctionnelle uniquement

### Coûts Prévisibles
- **Infrastructure** : ~$1,500/mois (On-Demand) ou ~$1,000/mois (Reserved Instances)
- **Pas de redéveloppement** : Économie sur les coûts de modernisation
- **ROI rapide** : Bénéfices cloud immédiats

### Bénéfices Cloud Immédiats
- **Élasticité** : Scaling vertical facile (changement type instance)
- **Résilience** : Snapshots automatiques, instance standby Multi-AZ
- **Monitoring** : CloudWatch pour visibilité centralisée
- **Sécurité** : Chiffrement EBS, isolation réseau VPC

### Évolution Future
- **Base pour modernisation** : Migration vers RDS SQL Server ultérieure
- **Refactoring progressif** : Remplacement scripts par Lambda/Batch
- **Optimisation continue** : Ajustement sizing, migration services managés

---

## Différences avec Infrastructure Actuelle

| Composant | Actuel (On-Premise) | Lift & Shift (AWS) |
|-----------|---------------------|---------------------|
| Serveur Application | AIX 7.2 physique | EC2 Linux (c6i.2xlarge) |
| Base de Données | Sybase ASE 16.0 SP2 (AIX) | Sybase ASE 16.0 SP2 (EC2 r6i.2xlarge) |
| Stockage | Disques locaux AIX | EBS (gp3 + io2) |
| Réseau | LAN on-premise | VPC + Direct Connect |
| Monitoring | Dynatrace, CloudWatch | CloudWatch |
| Backup | Backup AIX | AWS Backup (snapshots EBS) |
| Haute Disponibilité | Serveur standby physique | Instance EC2 standby Multi-AZ |
| Orchestration | Control-M on-premise | Control-M on-premise (inchangé) |
| Transfert Fichiers | MFT on-premise | MFT on-premise (inchangé) |

---

## Notes Opérationnelles

- Control-M reste on-premise et déclenche les jobs sur EC2 via SSH ou API
- MFT reste on-premise pour compatibilité avec systèmes existants
- Direct Connect assure connectivité réseau dédiée et performante
- Instance EC2 dans Private Subnet pour sécurité (pas d'accès internet direct)
- NAT Gateway dans Public Subnet pour accès internet sortant (patches, updates)
- CloudWatch collecte métriques et logs pour monitoring centralisé
- AWS Backup automatise les snapshots EBS quotidiens
- Haute disponibilité via instance standby en AZ-2 (failover manuel ou automatisé)
- Migration via AWS Application Migration Service (MGN) pour réplication continue
