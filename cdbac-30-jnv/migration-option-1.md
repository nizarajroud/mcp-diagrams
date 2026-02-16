
Objectif : Diagramme d'architecture de migration Lift & Shift CDBAC - Sybase ASE vers AWS EC2

Créer un diagramme représentant l'architecture du processus de migration temporaire (non l'architecture finale) pour le système CDBAC de la Banque Nationale du Canada
depuis SAP ASE 16.0 SP2 sur AIX on-premises vers Amazon EC2.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


## **Composants à Inclure**

### **1. Environnement Source On-Premises**
- **Serveur AIX 7.2** avec SAP ASE 16.0 SP2
- **Base de données CDBAC** :
  - 100+ Stored Procedures
  - Scripts Kornshell
  - Configuration : sp_setreptable activé, RepAgent désactivé
- **Systèmes sources amont** :
  - SIS OSS (fichiers TIF directs)
  - AS400 via MFT (fichiers Sidecar, Position Murex, Réconciliation DAS)
- **Port** : 5000 (TDS protocol)

### **2. Connectivité Réseau**
- **AWS Direct Connect** (connexion dédiée)
  - Latence faible
  - Bande passante élevée
  - Connexion sécurisée et stable
- **Région AWS** : ca-central-1 (Montréal)

### **3. VPC AWS Migration**
- **Nom** : "VPC Migration CDBAC"
- **Subnets** :
  - **Subnet privé 1a** : DMS Replication Instance (primary)
  - **Subnet privé 1b** : DMS Replication Instance (standby Multi-AZ)
  - **Subnet public** : Bastion Host / Jump Server (accès RDP)
  - **Subnet privé 2** : EC2 Windows SSMA (optionnel si conversion schéma nécessaire)

### **4. AWS DMS Replication Instance**
- **Type** : dms.c5.xlarge ou dms.r5.xlarge
- **Configuration** :
  - Multi-AZ : Activé (haute disponibilité)
  - Storage : 200GB+ (selon volumétrie logs CDC)
  - Engine version : Latest
- **Fonction** : Migration Full Load + CDC continu
- **Source Endpoint** :
  - Engine : SAP ASE 16.0 SP2
  - Connection : Via Direct Connect
  - Port : 5000
  - Extra connection attributes : enableReplication=true
- **Target Endpoint** :
  - Engine : SAP ASE (même version ou compatible)
  - Connection : Via VPC interne
  - Port : 5000

### **5. Amazon S3**
- **Bucket** : "cdbac-migration-staging"
- **Contenu** :
  - Backups temporaires (dump/load)
  - Fichiers BCP
  - Logs DMS
  - Scripts de validation
- **Configuration** :
  - Versioning activé
  - Encryption : SSE-S3 ou SSE-KMS
  - Lifecycle policies

### **6. EC2 Windows - SSMA Host (Optionnel)**
- **OS** : Windows Server 2019/2022
- **Instance type** : m5.xlarge
- **Logiciel** : SSMA for Sybase (si conversion schéma vers SQL Server prévue)
- **Fonction** : Évaluation et conversion schéma (phase préparatoire)
- **Accès** : Remote Desktop via Bastion Host

### **7. Sécurité**
- **Security Groups** :
  - SG-DMS : Ports 5000 (Sybase source/target)
  - SG-Bastion : Port 3389 (RDP)
  - SG-SSMA : Ports 5000, 1433
- **AWS Secrets Manager** :
  - Credentials SAP ASE source
  - Credentials SAP ASE target (EC2)
  - VPC Endpoint pour accès privé
- **IAM Roles** :
  - DMS service role (dms-vpc-role, dms-cloudwatch-logs-role)
  - EC2 role pour accès S3
  - CloudWatch logs role
- **Encryption** :
  - Transit : TLS 1.2+
  - At-rest : AWS KMS

### **8. Monitoring et Logging**
- **Amazon CloudWatch** :
  - Métriques DMS : CDCLatency, FullLoadThroughput, CPUUtilization
  - Logs DMS : Task logs, error logs
  - Alarmes : CDC lag > 5min, erreurs réplication
- **AWS CloudTrail** : Audit des actions API
- **VPC Flow Logs** : Monitoring trafic réseau

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


## **Flux de Migration (Séquentiels)**

### **Phase 1 : Préparation et Évaluation**
Flux 1 : AIX SAP ASE → Direct Connect → EC2 SSMA (optionnel)
- Connexion TDS port 5000
- Analyse schéma source
- Génération rapport d'évaluation

Flux 2 : EC2 SSMA → S3
- Sauvegarde rapports d'évaluation
- Scripts de conversion

### **Phase 2 : Migration Full Load**
Flux 3 : AIX SAP ASE → Direct Connect → DMS Source Endpoint
- Lecture complète des données source
- Port 5000, protocole TDS

Flux 4 : DMS Replication Instance → DMS Target Endpoint (EC2 SAP ASE)
- Transfert complet des données
- Création tables et indexes

Flux 5 : DMS → S3 (staging temporaire)
- Backup intermédiaire
- Logs de migration

Flux 6 : DMS → CloudWatch
- Métriques Full Load
- Logs progression

### **Phase 3 : CDC (Change Data Capture)**
Flux 7 : AIX SAP ASE → DMS (continu)
- Capture modifications temps réel
- Lecture transaction logs (dbcc logtransfer)
- Flux continu

Flux 8 : DMS → EC2 SAP ASE Target (continu)
- Application changements temps réel
- Synchronisation continue

Flux 9 : DMS → CloudWatch (continu)
- Métriques CDC : CDCLatency, CDCChanges
- Alarmes si lag > seuil

### **Phase 4 : Validation**
Flux 10 : DMS ↔ S3
- Validation intégrité données
- Checksums, row counts
- Rapports de validation

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


## **Annotations Requises**

### **Titre et Contexte**
- **Titre** : "Architecture de Migration CDBAC - SAP ASE vers AWS EC2 (Lift & Shift)"
- **Sous-titre** : "Processus de migration temporaire - Phases : Évaluation, Full Load, CDC"
- **Note importante** : "Architecture de migration temporaire - Non l'architecture opérationnelle finale"

### **Légende des Phases**
- **Phase 1** : Préparation et Évaluation (EC2 SSMA - optionnel)
- **Phase 2** : Migration Full Load (AWS DMS)
- **Phase 3** : Réplication Continue CDC (AWS DMS)
- **Phase 4** : Validation et Tests

### **Informations Techniques**
- **Volumétrie** : ~15 fichiers/jour (jusqu'à 4.5GB+)
- **Environnement source** : AIX 7.2 incompatible EC2 natif (nécessite migration)
- **Version SAP ASE** : 16.0 SP2 (source et cible)
- **Protocole** : TDS (Tabular Data Stream)
- **Ports** : 5000 (SAP ASE)
- **Encryption** : TLS 1.2+ (transit), KMS (at-rest)
- **Région** : ca-central-1 (Montréal)
- **Durée estimée** : Selon volumétrie et bande passante Direct Connect

### **Sécurité**
- Direct Connect pour connexion sécurisée et stable
- Security Groups restrictifs (principe du moindre privilège)
- Chiffrement en transit (TLS 1.2+) et at-rest (KMS)
- IAM roles avec principe du moindre privilège
- Secrets Manager pour gestion credentials
- Multi-AZ pour haute disponibilité DMS

### **Limitations et Prérequis SAP ASE**
- 1 seule tâche CDC par base SAP ASE
- sp_setreptable activé sur tables source
- RepAgent désactivé sur base source
- Truncation point : $replication_truncation_point dans syslogshold
- Base source < 64 TB

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


## **Composants à EXCLURE**

- ❌ EC2 cible final pour SAP ASE (architecture post-migration)
- ❌ Architecture opérationnelle post-migration
- ❌ Systèmes consommateurs finaux (MIDAS, DWH, SmartStream, GEAC)
- ❌ Control-M (ordonnanceur production)
- ❌ MFT distribution finale
- ❌ Load Balancers
- ❌ Auto Scaling Groups
- ❌ Route 53
- ❌ Applications clientes finales

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


## **Outils de Migration (selon documentation AWS)**

Option 1 : AWS DMS (recommandé pour migration avec CDC)
- Full Load + CDC continu
- Minimal downtime
- Monitoring intégré

Option 2 : Outils natifs SAP ASE (alternative)
- ASE Cockpit
- Sybase Central for ASE
- DBA Cockpit
- dump/load, bcp utility

Recommandation AWS : Utiliser AWS DMS pour migration avec downtime minimal et CDC continu.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
