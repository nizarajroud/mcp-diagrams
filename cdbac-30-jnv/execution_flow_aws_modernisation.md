# Architecture AWS Cible - Flux d'Exécution

## Vue d'ensemble
Ce document décrit le flux d'exécution complet de l'architecture AWS modernisée pour le système CDBAC à la Banque Nationale du Canada, utilisant l'approche Refactor avec des services managés AWS.

---

## Phase d'Ingestion des Données

### Étape 1 : Transfert SIS/OSS vers DX
**SIS/OSS → Direct Connect (DX)**
- Les fichiers TIF du système SIS/OSS sont transférés via AWS Direct Connect

### Étape 2 : DX vers S3 Landing Zone
**DX → S3 Landing Zone**
- Direct Connect achemine les fichiers TIF vers le bucket S3 Landing Zone

### Étapes 3a, 3b, 3c : Sources AS400 vers Transfer Family
**Systèmes AS400 → AWS Transfer Family**
- **3a** : Murex envoie ses fichiers vers AWS Transfer Family
- **3b** : Sidecar envoie ses fichiers vers AWS Transfer Family
- **3c** : Reconciliation envoie ses fichiers vers AWS Transfer Family

### Étape 4 : Transfer Family vers DX
**AWS Transfer Family → Direct Connect**
- Transfer Family transfère les fichiers AS400 via Direct Connect

### Étape 5 : DX vers S3 Landing Zone
**DX → S3 Landing Zone**
- Les fichiers AS400 arrivent dans le bucket S3 Landing Zone

---

## Phase de Validation et Orchestration

### Étape 6 : Validation des Fichiers
**S3 Landing Zone → Lambda File Validation**
- Lambda valide le format et l'intégrité des fichiers reçus

### Étape 7 : Déclenchement EventBridge
**Lambda File Validation → EventBridge**
- Lambda notifie EventBridge après validation réussie

### Étape 8 : Orchestration Step Functions
**EventBridge → Step Functions**
- EventBridge déclenche le workflow Step Functions pour orchestrer le traitement

---

## Phase de Traitement

### Étapes 9a, 9b, 9c : Exécution des Traitements
**Step Functions → Options de Compute**
- **9a** : Step Functions invoque Lambda pour les scripts légers
- **9b** : Step Functions lance AWS Batch pour les jobs lourds
- **9c** : Step Functions démarre ECS/Fargate pour les traitements conteneurisés

### Étapes 10a, 10b, 10c : Accès à la Base de Données
**Compute Options → RDS SQL**
- **10a** : Lambda exécute des requêtes sur RDS SQL
- **10b** : AWS Batch traite les données dans RDS SQL
- **10c** : ECS/Fargate accède à RDS SQL

### Étape 11 : Invocation de Procédures Stockées
**Lambda → Stored Procedures**
- Lambda peut invoquer directement les procédures stockées pour la logique métier complexe

### Étapes 12a & 12b : Interaction Base de Données-Procédures
**RDS SQL ↔ Stored Procedures** (bidirectionnel)
- **12a** : RDS SQL invoque les procédures stockées
- **12b** : Les procédures stockées exécutent des requêtes sur RDS SQL
- Relation bidirectionnelle représentée par des lignes pointillées

---

## Phase de Sortie

### Étape 13 : Export des Données Traitées
**RDS SQL → S3 Processed**
- Les données traitées sont exportées de RDS SQL vers le bucket S3 Processed

### Étape 14 : Préparation de la Distribution
**S3 Processed → AWS Transfer Family**
- Transfer Family récupère les fichiers traités depuis S3 Processed

---

## Phase de Distribution

### Étape 15a : Distribution vers SAP GL
**AWS Transfer Family → SAP GL**
- Envoi des données financières vers SAP Grand Livre

### Étape 15b : Distribution vers Smart Stream
**AWS Transfer Family → Smart Stream**
- Envoi des données financières vers Smart Stream

### Étape 15c : Distribution vers Data Warehouse
**AWS Transfer Family → Data Warehouse**
- Chargement des données dans l'entrepôt de données

### Étape 15d : Distribution vers Midas
**AWS Transfer Family → Midas**
- Envoi des données vers le système Midas

---

## Composants Clés

### Sources de Données
- **SIS/OSS** : Système d'opérations fournissant les fichiers TIF
- **Systèmes AS400** : Systèmes legacy (Murex, Sidecar, Reconciliation)

### Connectivité
- **AWS Direct Connect (DX)** : Connexion réseau dédiée on-premises vers AWS
- **AWS Transfer Family** : Service managé pour transferts de fichiers sécurisés (SFTP/FTPS)

### Ingestion et Validation
- **S3 Landing Zone** : Bucket de réception des fichiers entrants
- **Lambda File Validation** : Fonction de validation des fichiers

### Orchestration
- **EventBridge** : Service d'événements pour déclencher les workflows (remplace Control-M)
- **Step Functions** : Orchestration visuelle des workflows de traitement

### Compute (Options de Traitement)
- **Lambda** : Fonctions serverless pour scripts légers et transformations rapides
- **AWS Batch** : Service managé pour jobs batch lourds et de longue durée
- **ECS/Fargate** : Conteneurs serverless pour applications complexes

### Base de Données
- **RDS SQL (Multi-AZ)** : Base de données SQL Server managée avec haute disponibilité
- **Stored Procedures** : Procédures stockées pour la logique métier

### Stockage
- **S3 Processed** : Bucket pour les données traitées prêtes à la distribution

### Sécurité et Monitoring
- **KMS** : Gestion des clés de chiffrement
- **Secrets Manager** : Gestion sécurisée des credentials
- **CloudWatch** : Monitoring, logs et métriques

### Systèmes Cibles
- **SAP GL** : Système de Grand Livre SAP
- **Smart Stream** : Système de reporting financier
- **Data Warehouse** : Entrepôt de données d'entreprise
- **Midas** : Système de reporting additionnel

---

## Modèles d'Exécution

### Modèle 1 : Traitement Léger avec Lambda
1. Sources → DX → S3 Landing → Validation → EventBridge → Step Functions → Lambda → RDS SQL → S3 Processed → Transfer Family → Cibles

### Modèle 2 : Traitement Lourd avec AWS Batch
1. Sources → DX → S3 Landing → Validation → EventBridge → Step Functions → AWS Batch → RDS SQL → S3 Processed → Transfer Family → Cibles

### Modèle 3 : Traitement Conteneurisé avec ECS/Fargate
1. Sources → DX → S3 Landing → Validation → EventBridge → Step Functions → ECS/Fargate → RDS SQL → S3 Processed → Transfer Family → Cibles

### Modèle 4 : Traitement avec Procédures Stockées
1. Sources → DX → S3 Landing → Validation → EventBridge → Step Functions → Lambda → Stored Procedures → RDS SQL → S3 Processed → Transfer Family → Cibles

---

## Avantages de l'Architecture Modernisée

### Services Managés
- **RDS SQL Multi-AZ** : Haute disponibilité native, backups automatiques, patching géré
- **Lambda** : Serverless, scalabilité automatique, paiement à l'usage
- **Step Functions** : Orchestration visuelle, gestion d'état native, retry automatique
- **EventBridge** : Découplage des composants, routage d'événements flexible

### Sécurité
- **Chiffrement** : KMS pour encryption at-rest et in-transit
- **Gestion des secrets** : Secrets Manager avec rotation automatique
- **Monitoring** : CloudWatch pour logs centralisés et alertes

### Haute Disponibilité
- **Multi-AZ** : RDS déployé sur plusieurs zones de disponibilité
- **Serverless** : Lambda et Fargate sans gestion de serveurs
- **Résilience** : Step Functions avec retry et error handling automatiques

### Modernisation
- **Élimination de la dette technique** : Migration de Sybase vers RDS SQL Server
- **Remplacement de Control-M** : EventBridge pour orchestration cloud-native
- **Refactoring** : Scripts KSH/SQR/SQT remplacés par Lambda/Batch/ECS
- **80% de modernisation** : Adoption massive de services managés AWS

---

## Notes Opérationnelles

- EventBridge remplace Control-M pour l'orchestration des traitements planifiés
- Step Functions gère les workflows complexes avec gestion d'état et retry automatique
- Trois options de compute (Lambda, Batch, ECS) selon la nature des traitements
- RDS SQL Multi-AZ assure la haute disponibilité sans gestion manuelle
- AWS Transfer Family remplace la plateforme MFT on-premises
- Tous les composants sont monitorés via CloudWatch
- Sécurité renforcée avec KMS et Secrets Manager
