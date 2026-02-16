# Architecture AWS - Migration Sybase ASE vers SQL Server - Flux d'Exécution

## Vue d'ensemble
Ce document décrit le flux d'exécution complet de la migration d'une base de données SAP ASE (Sybase) on-premises (AIX) vers Amazon RDS SQL Server sur AWS, utilisant AWS DMS et SSMA.

---

## Phase 1 : Conversion de Schéma (SSMA)

### Étape 1 : Connexion Source Sybase
**SAP ASE (On-Premises) → Direct Connect**
- Connexion depuis le serveur AIX hébergeant SAP ASE
- Protocole : TDS (Tabular Data Stream)
- Port : 5000
- Prérequis : sp_setreptable activé, RepAgent désactivé

### Étape 2 : Analyse par SSMA
**Direct Connect → EC2 SSMA**
- EC2 Windows Server avec SSMA for Sybase installé
- Type d'instance : m5.xlarge ou m5.2xlarge
- SSMA se connecte à SAP ASE via Direct Connect
- Analyse du schéma source (tables, vues, procédures stockées, triggers)

### Étape 3 : Génération de Rapports
**EC2 SSMA → S3 Reports**
- SSMA génère un rapport d'évaluation détaillé
- Identification des objets convertibles automatiquement
- Liste des problèmes de conversion nécessitant intervention manuelle
- Stockage des rapports dans S3 pour archivage et consultation

### Étape 4 : Déploiement du Schéma Converti
**EC2 SSMA → RDS SQL Server**
- Conversion du schéma SAP ASE vers SQL Server
- Génération de scripts SQL
- Déploiement du schéma sur RDS SQL Server
- Création des tables, vues, procédures stockées converties

---

## Phase 2 : Migration des Données (DMS Full Load)

### Étape 5 : Connexion Source DMS
**SAP ASE (On-Premises) → Direct Connect**
- Préparation de la source pour la migration
- Configuration : enableReplication=true, charset=iso_1
- Connexion via Direct Connect pour performance optimale

### Étape 6 : Configuration Source Endpoint
**Direct Connect → DMS Source Endpoint**
- Création du Source Endpoint dans DMS
- Engine : SAP ASE 15.7/16.x
- Credentials récupérés depuis Secrets Manager
- Extra connection attributes configurés

### Étape 7 : Initialisation de l'Instance DMS
**DMS Source Endpoint → DMS Instance**
- DMS Replication Instance (Multi-AZ)
- Type : dms.c5.xlarge ou dms.r5.xlarge
- Storage : 200GB+ pour logs CDC
- Lecture des données depuis SAP ASE

### Étape 8 : Transfert vers Target Endpoint
**DMS Instance → DMS Target Endpoint**
- Configuration du Target Endpoint
- Engine : SQL Server (RDS)
- Credentials récupérés depuis Secrets Manager
- Préparation du transfert vers RDS

### Étape 9 : Chargement dans RDS SQL Server
**DMS Target Endpoint → RDS SQL Server**
- Migration Full Load (transfert complet initial)
- Chargement de toutes les tables et données
- Validation de l'intégrité des données
- Phase nécessitant un downtime de la source

---

## Phase 3 : Réplication Continue (CDC)

### Étape 10 : Logs de Migration
**DMS Instance → S3 Reports**
- Logs de la tâche de réplication
- Métriques de performance (FullLoadThroughput)
- Rapports d'erreurs et avertissements
- Stockage dans S3 pour analyse et audit

### Étape 11 : Monitoring en Temps Réel
**DMS Instance → CloudWatch**
- Métriques DMS :
  - CDCLatency (latence de réplication)
  - CDCChanges (nombre de changements capturés)
  - FullLoadThroughput (débit de chargement)
- Métriques RDS :
  - CPU, IOPS, Connections
  - Storage, Network throughput
- Logs : DMS task logs, RDS error logs

### Étape 12 : Notifications et Alertes
**CloudWatch → SNS**
- Alarmes configurées :
  - CDC lag > 5 minutes
  - Erreurs de réplication DMS
  - Utilisation CPU/IOPS RDS élevée
- Notifications SNS vers l'équipe d'exploitation
- Emails, SMS ou intégration avec systèmes de ticketing

---

## Composants Clés

### Source On-Premises
- **SAP ASE (Sybase)** : Base de données source sur serveur AIX
  - Version : 15.7 ou 16.x
  - Configuration : sp_setreptable activé, RepAgent désactivé
  - Port : 5000 (TDS protocol)

### Connectivité
- **AWS Direct Connect** : Connexion réseau dédiée on-premises vers AWS
  - Bande passante : 1 Gbps recommandé
  - Latence réduite pour migration performante
  - Connexion sécurisée et stable

### Conversion de Schéma
- **EC2 SSMA** : Instance Windows avec SSMA for Sybase
  - Type : m5.xlarge ou m5.2xlarge
  - OS : Windows Server 2019/2022
  - Rôle : Analyse, conversion et déploiement du schéma

### Migration des Données
- **DMS Instance** : Instance de réplication AWS DMS
  - Type : dms.c5.xlarge ou dms.r5.xlarge
  - Multi-AZ : Activé pour haute disponibilité
  - Storage : 200GB+ pour logs CDC
  
- **DMS Source Endpoint** : Point de connexion vers SAP ASE
  - Engine : SAP ASE
  - Extra attributes : enableReplication=true, charset=iso_1
  
- **DMS Target Endpoint** : Point de connexion vers RDS SQL Server
  - Engine : SQL Server
  - Port : 1433

### Base de Données Cible
- **RDS SQL Server** : Base de données managée SQL Server
  - Edition : Standard ou Enterprise
  - Version : SQL Server 2019/2022
  - Multi-AZ : Activé pour haute disponibilité
  - Instance : db.r5.xlarge ou supérieur
  - Storage : gp3 ou io2 selon IOPS requis
  - Automated backups : 7-35 jours

### Stockage et Logs
- **S3 Reports** : Bucket pour rapports et logs
  - Rapports d'évaluation SSMA
  - Scripts SQL convertis
  - Logs de migration DMS
  - Versioning activé
  - Lifecycle policies configurées

### Sécurité
- **Secrets Manager** : Gestion sécurisée des credentials
  - Credentials SAP ASE
  - Credentials RDS SQL Server
  - Rotation automatique des secrets
  
- **KMS** : Gestion des clés de chiffrement
  - Encryption at-rest pour RDS
  - Encryption at-rest pour S3
  - Encryption in-transit : TLS 1.2+

### Monitoring
- **CloudWatch** : Monitoring centralisé
  - Métriques DMS et RDS
  - Logs centralisés
  - Dashboards personnalisés
  
- **SNS** : Service de notifications
  - Alertes en temps réel
  - Intégration avec équipes d'exploitation

---

## Phases de Migration

### Phase 1 : Évaluation et Conversion (SSMA)
**Durée estimée : 2-4 semaines**

1. Installation et configuration SSMA sur EC2
2. Connexion à SAP ASE source via Direct Connect
3. Analyse complète du schéma source
4. Génération du rapport d'évaluation
5. Identification des problèmes de conversion
6. Conversion du schéma vers SQL Server
7. Résolution des problèmes de conversion manuelle
8. Déploiement du schéma sur RDS SQL Server
9. Validation du schéma converti

### Phase 2 : Migration Full Load (DMS)
**Durée estimée : 1-3 jours (selon volumétrie)**

1. Configuration des endpoints DMS (source et target)
2. Création de la tâche de réplication DMS
3. Configuration des paramètres de migration
4. Lancement du Full Load
5. Monitoring du transfert via CloudWatch
6. Validation de l'intégrité des données
7. Vérification des row counts et checksums

**Note** : Cette phase nécessite un downtime de la source

### Phase 3 : CDC Continu (DMS)
**Durée : Continue jusqu'au cutover final**

1. Activation de la réplication CDC
2. Capture des changements depuis SAP ASE transaction logs
3. Réplication temps réel vers RDS SQL Server
4. Monitoring de la latence CDC (CDCLatency)
5. Gestion du truncation point ($replication_truncation_point)
6. Validation continue des données

**Limitation critique** : 1 seule tâche CDC par base SAP ASE

### Phase 4 : Validation et Cutover
**Durée estimée : 1-2 semaines**

1. Tests fonctionnels sur RDS SQL Server
2. Tests de performance et optimisation
3. Validation complète des données
4. Préparation du plan de cutover
5. Arrêt de la source SAP ASE
6. Synchronisation finale via CDC
7. Basculement des applications vers RDS
8. Validation post-migration
9. Désactivation de la réplication DMS

---

## Considérations Techniques

### Prérequis SAP ASE
- **sp_setreptable** : Doit être activé sur toutes les tables à répliquer
- **RepAgent** : Doit être désactivé (conflit avec DMS)
- **Transaction logs** : Espace suffisant pour éviter overflow
- **Truncation point** : Monitoring de $replication_truncation_point

### Limitations DMS avec SAP ASE
- **1 seule tâche CDC** par base SAP ASE
- **Types UDT** : User-Defined Types non supportés (créés comme NULL)
- **Renommage** : Impossible de renommer tables/colonnes pendant CDC
- **Binary values** : Zero values en fin de binary truncated
- **Merge operations** : Non supportées en CDC
- **Rollback triggers** : Non supportés avec data row locking

### Méthode CDC
- **dbcc logtransfer** : Méthode utilisée par DMS pour capturer les changements
- Lecture des transaction logs SAP ASE
- Réplication asynchrone vers RDS SQL Server
- Latence typique : < 5 minutes

### Sécurité et Conformité
- **Encryption in-transit** : TLS 1.2+ obligatoire
- **Encryption at-rest** : AWS KMS pour RDS et S3
- **Credentials** : Stockés dans Secrets Manager avec rotation automatique
- **Audit** : CloudTrail activé pour traçabilité
- **Network isolation** : VPC avec subnets privés

### Monitoring et Alertes
- **Métriques critiques** :
  - CDCLatency < 5 minutes
  - FullLoadThroughput > seuil défini
  - RDS CPU < 80%
  - RDS IOPS < limite provisionnée
  
- **Alarmes CloudWatch** :
  - CDC lag élevé
  - Erreurs de réplication
  - Utilisation ressources RDS
  - Échecs de connexion

---

## Meilleures Pratiques

### Avant la Migration
1. **Tester SSMA** sur environnement non-production d'abord
2. **Évaluer la volumétrie** pour dimensionner DMS et RDS
3. **Identifier les dépendances** applicatives
4. **Préparer un plan de rollback** avec snapshots RDS
5. **Former les équipes** sur les outils AWS

### Pendant la Migration
1. **Monitorer le truncation point** pour éviter log overflow SAP ASE
2. **Surveiller CloudWatch** en continu
3. **Valider les données** régulièrement (checksums, row counts)
4. **Documenter les problèmes** et résolutions
5. **Communiquer** avec les parties prenantes

### Après la Migration
1. **Optimiser les performances** RDS (indexes, statistics)
2. **Configurer les backups** automatiques RDS
3. **Activer Enhanced Monitoring** sur RDS
4. **Mettre en place la rotation** des credentials via Secrets Manager
5. **Archiver les logs** de migration dans S3
6. **Désactiver DMS** après validation complète

---

## Volumétrie et Performance

### Données CDBAC
- **Fichiers quotidiens** : ~15 fichiers/jour (Lundi-Vendredi)
- **Taille maximale** : Jusqu'à 4.5GB+
- **Fenêtres de traitement** : 22h-04h et 06h-11h
- **SLA** : TIF à 23h, AS400 à 01h

### Dimensionnement Recommandé
- **DMS Instance** : dms.r5.xlarge (4 vCPUs, 32 GB RAM)
- **RDS SQL Server** : db.r5.2xlarge (8 vCPUs, 64 GB RAM)
- **Storage RDS** : io2 avec 10,000 IOPS provisionnés
- **Direct Connect** : 1 Gbps minimum

---

## Notes Opérationnelles

- La migration nécessite une fenêtre de downtime pour le Full Load initial
- CDC permet de minimiser le downtime final (synchronisation continue)
- Secrets Manager assure la rotation automatique des credentials
- CloudWatch fournit une visibilité complète sur la migration
- SNS permet une réactivité rapide en cas de problème
- RDS Multi-AZ assure la haute disponibilité post-migration
- AWS Backup automatise les sauvegardes RDS
