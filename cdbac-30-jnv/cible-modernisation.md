**Prompt pour génération de diagramme d'architecture AWS - Migration CDBAC vers RDS SQL Server**

**Contexte du projet :**
Migration modernisée du système CDBAC de la Banque Nationale du Canada vers AWS, avec adoption de services managés (Option 2 : Modernisation). Remplace une infrastructure Sybase on-premises par Amazon RDS SQL Server avec architecture serverless et haute disponibilité.

**Architecture à générer :**

**1. Composants On-Premises**
- Serveur AS400 : Source de fichiers (sidecar, positions Murex, réconciliation DAS)
- Serveur SIS OSS : Source de fichiers TIF
- Control-M Scheduler (V21-201) : Déjà déployé sur AWS, orchestre les traitements planifiés
- Plateforme MFT (Managed File Transfer) : Transfert de fichiers AS400 vers AWS

**2. Infrastructure AWS - VPC Multi-AZ**

**Connectivité :**
- VPC CDBAC avec 2 Availability Zones (AZ1, AZ2)
- AWS Direct Connect : Connexion on-premises vers AWS
- Chaque AZ contient :
  - 1 Private Subnet (compute/application)
  - 1 Data Subnet (base de données)
- NAT Gateway : Accès internet sortant depuis private subnets
- Security Groups et Network ACLs : Sécurité réseau par couche

**Couche Ingestion de Fichiers :**
- Amazon S3 Landing Zone : Réception de 15 fichiers quotidiens (lundi-vendredi), volumes jusqu'à 4.5+ GB
- AWS Lambda File Validation : Validation format et intégrité des fichiers
- Amazon EventBridge : Orchestration du traitement des fichiers

**Couche Compute et Traitement :**
- Amazon EC2 Windows Server : Héberge SSMA Tools pour migration initiale Sybase vers SQL Server
- AWS Lambda TIF Loader : Chargement des fichiers TIF dans RDS
- AWS Lambda Data Processing : Remplacement des scripts SQR/SQT/Kornshell existants
- AWS Step Functions : Orchestration des workflows quotidiens, remplace Control-M pour les jobs AWS

**Couche Base de Données (Services Managés) :**
- Amazon RDS for SQL Server Multi-AZ :
  - Instance principale en AZ1
  - Instance standby en AZ2 (réplication synchrone)
  - High Availability native
  - Automated backups et patching géré
- AWS Database Migration Service (DMS) : Réplication instance pour migration Sybase vers SQL Server
- Amazon RDS Proxy (optionnel) : Connection pooling

**Couche Stockage et Archivage :**
- Amazon S3 Processed Data : Stockage des données traitées
- Amazon S3 Glacier : Archivage long terme

**Sécurité et Conformité :**
- AWS KMS : Gestion des clés de chiffrement
- AWS Secrets Manager : Gestion et rotation des credentials DB
- AWS IAM : Gestion des accès
- AWS CloudWatch : Monitoring, métriques et logs
- AWS CloudTrail : Audit logs centralisés
- AWS Systems Manager : Parameter Store et patch management

**3. Systèmes Consommateurs (Downstream)**

**Infrastructure de Distribution :**
- MFT Outbound Boxes (AWS Transfer Family ou S3)

**Systèmes destinataires :**
- MIDAS (Reporting) : Reçoit ism-midas-sidecar.txt, ism-midas-daily/month/week.txt
- DWH (Data Warehouse) : Reçoit ism-dwh-sidecar.txt, ism-dwh-daily/month/week.txt, OSS_MTL_POS
- SmartStream (SMS) Grand Livre FBN : Reçoit FBNSMS.GL.SOLDES, FBNSMS.GL.TRANSACTIONS
- SAP (GEAC/LOB) Grand Livre BNC : Reçoit EIN.TRANSACTIONS/SOLDES, rpt_recon_cdb, acptxn_daily.txt

**4. Flux de Données**

**Flux Entrants :**
- AS400 → MFT Platform → S3 Landing Zone
- SIS OSS → S3 Landing Zone (direct)
- Control-M → EventBridge (déclenchement planifié)

**Flux de Traitement :**
- S3 Landing Zone → File Validation Lambda → EventBridge
- EventBridge → Step Functions
- Step Functions → Lambda TIF Loader → RDS SQL Server
- Step Functions → Lambda Data Processing → RDS SQL Server
- MFT → S3 Landing Zone → Lambda Processing

**Flux Base de Données :**
- DMS → RDS SQL Server (migration initiale Sybase vers SQL Server)
- RDS SQL Server Primary (AZ1) ↔ RDS SQL Server Standby (AZ2) (réplication synchrone Multi-AZ)

**Flux Sortants :**
- RDS SQL Server → Lambda Processing → S3 Processed Data
- S3 Processed Data → MFT Outbound → Systèmes Consommateurs (MIDAS, DWH, SmartStream, SAP)

**Flux Sécurité et Monitoring :**
- Tous composants → CloudWatch (monitoring et logs)
- Tous composants → CloudTrail (audit)
- KMS → RDS, S3, Lambda (encryption at-rest et in-transit)
- Secrets Manager → RDS SQL Server (rotation credentials)

**Flux Accès Administrateur :**
- Administrateurs → AWS Systems Manager Session Manager → EC2
- Administrateurs → Amazon RDS Console → RDS SQL Server

**5. Caractéristiques Opérationnelles**

**Volume et SLA :**
- 15 fichiers quotidiens (lundi-vendredi)
- Volumes jusqu'à 4.5+ GB
- Fenêtres de traitement : 22h-04h et 06h-11h
- SLA : TIF à 23h, AS400 à 01h

**Haute Disponibilité et Sécurité :**
- Architecture Multi-AZ
- Automated backups et patching (RDS managed)
- Encryption at-rest (KMS) et in-transit (TLS)
- Serverless Lambda pour scalabilité automatique

**Différenciateurs Option 2 (Modernisation) :**
- Amazon RDS SQL Server : Service managé avec patching automatique, HA native, backups automatisés
- AWS Lambda : Serverless, scalabilité automatique, sans gestion de serveurs
- AWS Step Functions : Workflows visuels, orchestration native AWS
- Élimination de la dette technique Sybase
- 80% de modernisation des composants

**Titre du diagramme :** Architecture AWS Cible - Option 2 : Modernisation CDBAC avec RDS SQL Server

**Sous-titre :** Migration Banque Nationale du Canada - Services Managés AWS