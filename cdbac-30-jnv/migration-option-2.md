Objectif : Diagramme d'architecture AWS pour migration Sybase ASE vers SQL Server

Créer un diagramme représentant l'architecture de migration d'une base de données SAP ASE (Sybase) on-premises (AIX) vers SQL Server sur AWS, conforme aux meilleures
pratiques AWS DMS et SSMA.

Composants à inclure :

1. Environnement Source On-Premises
- Serveur AIX avec SAP ASE (Sybase)
- Nom : "CDBAC Production - SAP ASE on AIX"
- Configuration : sp_setreptable activé, RepAgent désactivé
- Port : 5000 (TDS protocol)

2. Connectivité Réseau
- AWS Direct Connect (connexion principale, recommandé pour migration)
- AWS Site-to-Site VPN (backup/failover)
- Région : ca-central-1 (Montréal)

3. VPC AWS (Multi-AZ)
- Subnet privé 1a : DMS Replication Instance
- Subnet privé 1b : DMS Replication Instance (standby Multi-AZ)
- Subnet privé 2 : EC2 Windows avec SSMA for Sybase
- Subnet privé 3a : RDS SQL Server (primary)
- Subnet privé 3b : RDS SQL Server (standby Multi-AZ)

4. Sécurité
- AWS Secrets Manager (credentials SAP ASE et SQL Server)
- VPC Endpoints (Secrets Manager, S3)
- Security Groups avec règles minimales
- IAM Roles : DMS service role, EC2 SSMA role, RDS monitoring role
- Encryption : TLS 1.2+ (transit), KMS (at-rest)

5. Conversion de Schéma (SSMA)
- EC2 Windows Server 2019/2022
- SSMA for Sybase (dernière version)
- Type d'instance : m5.xlarge ou m5.2xlarge (selon volumétrie)
- Connexions :
  - Source SAP ASE via Direct Connect
  - Target RDS SQL Server via VPC
  - S3 pour rapports et scripts SQL

6. AWS DMS (Migration des Données)
- DMS Replication Instance :
  - Type : dms.c5.xlarge ou dms.r5.xlarge (selon charge)
  - Multi-AZ activé (haute disponibilité)
  - Storage : 200GB+ (selon logs CDC)
- Source Endpoint :
  - Engine : SAP ASE 15.7/16.x
  - Extra connection attributes : enableReplication=true, charset=iso_1
  - Via Direct Connect
- Target Endpoint :
  - Engine : SQL Server (RDS)
  - Via VPC interne
- Replication Task :
  - Phase 1 : Full Load (migration initiale)
  - Phase 2 : CDC (Change Data Capture continu)
  - Limitation : 1 seule tâche CDC par base SAP ASE

7. Base de Données Cible
- Amazon RDS for SQL Server (recommandé)
  - Edition : Standard ou Enterprise
  - Version : SQL Server 2019/2022
  - Multi-AZ : Activé
  - Instance : db.r5.xlarge ou supérieur
  - Storage : gp3 ou io2 (selon IOPS requis)
  - Automated backups : 7-35 jours
  - Enhanced Monitoring activé

8. Stockage et Monitoring
- Amazon S3 :
  - Bucket : Rapports SSMA, logs DMS, scripts SQL convertis
  - Versioning activé
  - Lifecycle policies
- Amazon CloudWatch :
  - Métriques DMS (CDCLatency, FullLoadThroughput)
  - Métriques RDS (CPU, IOPS, Connections)
  - Alarmes : CDC lag > 5min, erreurs DMS
  - Logs : DMS task logs, RDS error logs
- AWS CloudTrail : Audit des actions

9. Services Additionnels
- AWS Systems Manager : Gestion EC2 SSMA
- Amazon SNS : Notifications alarmes
- VPC Flow Logs : Monitoring réseau

Flux de Migration :

Phase 1 : Évaluation et Conversion (SSMA)
1. EC2 SSMA → SAP ASE (via Direct Connect) : Analyse schéma source
2. SSMA → Génération rapport d'évaluation → S3
3. SSMA → Conversion schéma → Scripts SQL → S3
4. SSMA → Déploiement schéma → RDS SQL Server
5. SSMA → CloudWatch : Métriques conversion

Phase 2 : Migration Full Load (DMS)
1. DMS Source Endpoint → SAP ASE (via Direct Connect, port 5000)
2. DMS Replication Instance → Lecture données complètes
3. DMS Target Endpoint → RDS SQL Server (port 1433)
4. DMS → CloudWatch : Métriques Full Load
5. DMS → S3 : Logs migration

Phase 3 : CDC Continu (DMS)
1. SAP ASE transaction logs → DMS (dbcc logtransfer)
2. DMS → Capture changements temps réel
3. DMS → Réplication vers RDS SQL Server
4. DMS → CloudWatch : CDCLatency, CDCChanges
5. Truncation point : $replication_truncation_point dans syslogshold

Phase 4 : Monitoring et Validation
1. CloudWatch → Alarmes (CDC lag, erreurs)
2. SNS → Notifications équipe
3. RDS Performance Insights → Analyse requêtes
4. Validation données : Checksums, row counts

Annotations Requises :
- Zone source : "On-Premises - Infrastructure BNC (AIX)"
- Zone AWS : "AWS Cloud - ca-central-1 (Montréal)"
- Phase Full Load : "Migration initiale - Transfert complet (downtime)"
- Phase CDC : "Réplication continue - Changements temps réel"
- Volumétrie : "~15 fichiers/jour, jusqu'à 4.5GB+, Lundi-Vendredi"
- Limitation critique : "1 seule tâche CDC par base SAP ASE"
- Prérequis SAP ASE : "sp_setreptable activé, RepAgent désactivé"

Informations Techniques :
- Protocoles : TDS (SAP ASE et SQL Server)
- Ports : 5000 (SAP ASE), 1433 (SQL Server)
- Encryption : TLS 1.2+ (transit), AWS KMS (at-rest)
- Character Set : iso_1 (ou utf8 selon besoin)
- CDC Method : dbcc logtransfer (SAP ASE)
- Availability Zones : Minimum 2 AZs (Multi-AZ)

Considérations Spécifiques SAP ASE :
- Types de données UDT non supportés (créés comme NULL)
- Impossible de renommer tables/colonnes pendant CDC
- Zero values en fin de binary truncated
- Merge operations non supportées en CDC
- Rollback trigger events non supportés avec data row locking

Meilleures Pratiques :
- Tester SSMA sur environnement non-production d'abord
- Monitorer truncation point pour éviter log overflow
- Utiliser Secrets Manager pour rotation automatique credentials
- Activer Enhanced Monitoring sur RDS
- Configurer alarmes CloudWatch avant migration
- Prévoir rollback plan avec snapshots RDS

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


Cette version intègre les recommandations officielles AWS pour les migrations SAP ASE vers SQL Server, incluant les limitations documentées, les configurations DMS spé
cifiques, et les meilleures pratiques de sécurité et monitoring.