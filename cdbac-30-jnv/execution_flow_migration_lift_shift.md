# Architecture de Migration de Base de Données - Option Lift&Shift - Flux d'Exécution

## Vue d'ensemble
Ce document décrit le flux d'exécution complet du processus de migration Lift & Shift de la base de données SAP ASE 16.0 depuis un serveur AIX on-premises vers une instance EC2 sur AWS, utilisant AWS DMS et SSMA.

---

## Phase 1 : Évaluation et Conversion (SSMA - Optionnel)

### Étape 1 : Connexion Source Sybase
**SAP ASE 16.0 (On-Premises AIX) → Direct Connect**
- Connexion depuis le serveur AIX hébergeant SAP ASE 16.0 SP2
- Protocole : TDS (Tabular Data Stream)
- Port : 5000
- Prérequis : sp_setreptable activé, RepAgent désactivé

### Étape 2 : Analyse par SSMA
**Direct Connect → EC2 SSMA**
- EC2 Windows Server avec SSMA for Sybase installé
- Type d'instance : m5.xlarge ou m5.2xlarge
- SSMA se connecte à SAP ASE via Direct Connect
- Analyse du schéma source (tables, vues, procédures stockées, triggers)
- Évaluation de la compatibilité pour migration

### Étape 3 : Génération de Rapports
**EC2 SSMA → S3 Staging**
- SSMA génère un rapport d'évaluation détaillé
- Identification des objets à migrer
- Liste des problèmes potentiels
- Scripts de validation
- Stockage des rapports dans S3 pour archivage et consultation

---

## Phase 2 : Migration Full Load (DMS)

### Étape 4 : Connexion Source DMS
**SAP ASE 16.0 (On-Premises AIX) → Direct Connect**
- Préparation de la source pour la migration
- Configuration : enableReplication=true
- Connexion via Direct Connect pour performance optimale
- Lecture des données source

### Étape 5 : Configuration Source Endpoint
**Direct Connect → DMS Source Endpoint**
- Création du Source Endpoint dans DMS
- Engine : SAP ASE 16.0 SP2
- Credentials récupérés depuis Secrets Manager
- Extra connection attributes configurés
- Port : 5000

### Étape 6 : Initialisation de l'Instance DMS
**DMS Source Endpoint → DMS Instance**
- DMS Replication Instance (Multi-AZ)
- Type : dms.c5.xlarge ou dms.r5.xlarge
- Storage : 200GB+ pour logs CDC
- Lecture complète des données depuis SAP ASE source
- Transfert des données vers le target

### Étape 7 : Transfert vers Target Endpoint
**DMS Instance → DMS Target Endpoint**
- Configuration du Target Endpoint
- Engine : SAP ASE (même version ou compatible)
- Credentials récupérés depuis Secrets Manager
- Préparation du transfert vers EC2
- Port : 5000

### Étape 8 : Chargement dans EC2 SAP ASE
**DMS Target Endpoint → SAP ASE (EC2)**
- Migration Full Load (transfert complet initial)
- Chargement de toutes les tables et données
- Création des indexes et contraintes
- Validation de l'intégrité des données
- Phase nécessitant un downtime de la source

---

## Phase 3 : Réplication Continue (CDC)

### Étape 9 : Logs de Migration
**DMS Instance → S3 Staging**
- Logs de la tâche de réplication
- Métriques de performance (FullLoadThroughput)
- Rapports d'erreurs et avertissements
- Fichiers de validation (checksums, row counts)
- Backups temporaires
- Stockage dans S3 pour analyse et audit

### Étape 10 : Monitoring en Temps Réel
**DMS Instance → CloudWatch**
- Métriques DMS :
  - CDCLatency (latence de réplication)
  - CDCChanges (nombre de changements capturés)
  - FullLoadThroughput (débit de chargement)
  - CPUUtilization (utilisation CPU)
- Logs : DMS task logs, error logs
- Alarmes configurées pour détection proactive des problèmes

---

## Composants Clés

### Source On-Premises
- **SAP ASE 16.0 SP2** : Base de données source sur serveur AIX 7.2
  - Configuration : sp_setreptable activé, RepAgent désactivé
  - Port : 5000 (TDS protocol)
  - 100+ Stored Procedures
  - Scripts KornShell
  - Volumétrie : ~15 fichiers/jour, jusqu'à 4.5GB+

### Connectivité
- **AWS Direct Connect** : Connexion réseau dédiée on-premises vers AWS
  - Bande passante : 1 Gbps recommandé
  - Latence réduite pour migration performante
  - Connexion sécurisée et stable
  - Région : ca-central-1 (Montréal)

### Évaluation (Optionnel)
- **EC2 SSMA** : Instance Windows avec SSMA for Sybase
  - Type : m5.xlarge ou m5.2xlarge
  - OS : Windows Server 2019/2022
  - Rôle : Analyse et évaluation du schéma source
  - Génération de rapports de compatibilité

### Migration des Données
- **DMS Instance** : Instance de réplication AWS DMS
  - Type : dms.c5.xlarge ou dms.r5.xlarge
  - Multi-AZ : Activé pour haute disponibilité
  - Storage : 200GB+ pour logs CDC
  
- **DMS Source Endpoint** : Point de connexion vers SAP ASE source
  - Engine : SAP ASE 16.0 SP2
  - Extra attributes : enableReplication=true
  
- **DMS Target Endpoint** : Point de connexion vers SAP ASE cible
  - Engine : SAP ASE (même version)
  - Port : 5000

### Base de Données Cible
- **EC2 SAP ASE** : Instance EC2 avec SAP ASE installé
  - Type : r6i.2xlarge (8 vCPUs, 64 GB RAM)
  - OS : RHEL 8 ou Amazon Linux 2023
  - SAP ASE : Version 16.0 SP2 (identique à la source)
  - Storage : EBS io2 avec IOPS provisionnés
  - Placement : Subnet privé dans VPC

### Stockage et Logs
- **S3 Staging** : Bucket pour rapports, logs et backups temporaires
  - Rapports d'évaluation SSMA
  - Logs de migration DMS
  - Scripts de validation
  - Backups intermédiaires
  - Versioning activé
  - Lifecycle policies configurées

### Sécurité
- **Secrets Manager** : Gestion sécurisée des credentials
  - Credentials SAP ASE source
  - Credentials SAP ASE cible (EC2)
  - Rotation automatique des secrets
  - VPC Endpoint pour accès privé

### Monitoring
- **CloudWatch** : Monitoring centralisé
  - Métriques DMS (CDCLatency, FullLoadThroughput, CPUUtilization)
  - Logs DMS (task logs, error logs)
  - Alarmes : CDC lag > 5min, erreurs réplication
  - Dashboards personnalisés

---

## Phases de Migration

### Phase 1 : Évaluation (Optionnel)
**Durée estimée : 1-2 semaines**

1. Installation et configuration SSMA sur EC2
2. Connexion à SAP ASE source via Direct Connect
3. Analyse complète du schéma source
4. Génération du rapport d'évaluation
5. Identification des objets à migrer
6. Validation de la compatibilité
7. Documentation des prérequis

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
3. Réplication temps réel vers EC2 SAP ASE
4. Monitoring de la latence CDC (CDCLatency)
5. Gestion du truncation point ($replication_truncation_point)
6. Validation continue des données

**Limitation critique** : 1 seule tâche CDC par base SAP ASE

### Phase 4 : Validation et Cutover
**Durée estimée : 1-2 semaines**

1. Tests fonctionnels sur EC2 SAP ASE
2. Tests de performance et optimisation
3. Validation complète des données
4. Migration des scripts KornShell vers EC2
5. Tests des 100+ Stored Procedures
6. Préparation du plan de cutover
7. Arrêt de la source SAP ASE
8. Synchronisation finale via CDC
9. Basculement des applications vers EC2
10. Validation post-migration
11. Désactivation de la réplication DMS

---

## Considérations Techniques

### Prérequis SAP ASE Source
- **sp_setreptable** : Doit être activé sur toutes les tables à répliquer
- **RepAgent** : Doit être désactivé (conflit avec DMS)
- **Transaction logs** : Espace suffisant pour éviter overflow
- **Truncation point** : Monitoring de $replication_truncation_point
- **Base source** : < 64 TB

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
- Réplication asynchrone vers EC2 SAP ASE
- Latence typique : < 5 minutes

### Sécurité et Conformité
- **Encryption in-transit** : TLS 1.2+ obligatoire
- **Encryption at-rest** : EBS encryption pour EC2
- **Credentials** : Stockés dans Secrets Manager avec rotation automatique
- **Audit** : CloudTrail activé pour traçabilité
- **Network isolation** : VPC avec subnets privés
- **Security Groups** : Règles minimales (principe moindre privilège)

### Monitoring et Alertes
- **Métriques critiques** :
  - CDCLatency < 5 minutes
  - FullLoadThroughput > seuil défini
  - CPUUtilization < 80%
  - Erreurs de réplication = 0
  
- **Alarmes CloudWatch** :
  - CDC lag élevé
  - Erreurs de réplication
  - Utilisation ressources DMS
  - Échecs de connexion

---

## Différences avec Infrastructure Actuelle

### Changements Minimaux (Lift & Shift)

| Composant | Actuel (On-Premise) | Lift & Shift (AWS) |
|-----------|---------------------|---------------------|
| Serveur | AIX 7.2 physique | EC2 Linux (r6i.2xlarge) |
| Base de Données | SAP ASE 16.0 SP2 (AIX) | SAP ASE 16.0 SP2 (EC2) |
| Stored Procedures | 100+ procédures | 100+ procédures (identiques) |
| Scripts | KornShell sur AIX | KornShell sur EC2 Linux |
| Stockage | Disques locaux AIX | EBS io2 |
| Réseau | LAN on-premise | VPC + Direct Connect |
| Monitoring | Dynatrace, CloudWatch | CloudWatch |
| Backup | Backup AIX | EBS snapshots |

### Aucun Changement Applicatif
✅ **SAP ASE 16.0 SP2** : Version identique  
✅ **Stored Procedures** : Migrées sans modification  
✅ **Schéma de base** : Identique  
✅ **Scripts KornShell** : Adaptés pour Linux (compatibilité à valider)  
✅ **Port** : 5000 (inchangé)  
✅ **Protocole** : TDS (inchangé)

---

## Meilleures Pratiques

### Avant la Migration
1. **Évaluer avec SSMA** sur environnement non-production d'abord
2. **Dimensionner DMS et EC2** selon volumétrie
3. **Tester la compatibilité** des scripts KornShell sur Linux
4. **Préparer un plan de rollback** avec snapshots EBS
5. **Former les équipes** sur les outils AWS

### Pendant la Migration
1. **Monitorer le truncation point** pour éviter log overflow SAP ASE
2. **Surveiller CloudWatch** en continu
3. **Valider les données** régulièrement (checksums, row counts)
4. **Documenter les problèmes** et résolutions
5. **Communiquer** avec les parties prenantes

### Après la Migration
1. **Valider les 100+ Stored Procedures** sur EC2
2. **Tester les scripts KornShell** migrés
3. **Configurer les backups** automatiques EBS
4. **Optimiser les performances** (indexes, statistics)
5. **Mettre en place la rotation** des credentials via Secrets Manager
6. **Archiver les logs** de migration dans S3
7. **Désactiver DMS** après validation complète

---

## Volumétrie et Performance

### Données CDBAC
- **Fichiers quotidiens** : ~15 fichiers/jour (Lundi-Vendredi)
- **Taille maximale** : Jusqu'à 4.5GB+
- **Fenêtres de traitement** : 22h-04h et 06h-11h
- **SLA** : TIF à 23h, AS400 à 01h

### Dimensionnement Recommandé
- **DMS Instance** : dms.r5.xlarge (4 vCPUs, 32 GB RAM)
- **EC2 SAP ASE** : r6i.2xlarge (8 vCPUs, 64 GB RAM)
- **Storage EC2** : EBS io2 avec 10,000 IOPS provisionnés
- **Direct Connect** : 1 Gbps minimum

---

## Avantages de l'Approche Lift & Shift

### Migration Rapide
- **Durée** : 2-3 mois (vs 6-12 mois pour refactoring)
- **Risque réduit** : Pas de changements applicatifs
- **Tests simplifiés** : Validation fonctionnelle uniquement
- **Downtime minimal** : CDC permet synchronisation continue

### Coûts Prévisibles
- **Infrastructure** : ~$1,000-1,500/mois
- **Pas de redéveloppement** : Économie sur les coûts de modernisation
- **ROI rapide** : Bénéfices cloud immédiats

### Bénéfices Cloud Immédiats
- **Élasticité** : Scaling vertical facile (changement type instance)
- **Résilience** : Snapshots automatiques EBS
- **Monitoring** : CloudWatch pour visibilité centralisée
- **Sécurité** : Chiffrement EBS, isolation réseau VPC

### Évolution Future
- **Base pour modernisation** : Migration vers RDS SQL Server ultérieure
- **Refactoring progressif** : Remplacement scripts par Lambda/Batch
- **Optimisation continue** : Ajustement sizing, migration services managés

---

## Notes Opérationnelles

- La migration nécessite une fenêtre de downtime pour le Full Load initial
- CDC permet de minimiser le downtime final (synchronisation continue)
- Secrets Manager assure la rotation automatique des credentials
- CloudWatch fournit une visibilité complète sur la migration
- Direct Connect assure connectivité réseau dédiée et performante
- EC2 dans subnet privé pour sécurité (pas d'accès internet direct)
- Migration via AWS DMS pour réplication continue et downtime minimal
- Limitation critique : 1 seule tâche CDC par base SAP ASE
- Validation complète des 100+ Stored Procedures nécessaire post-migration
- Scripts KornShell nécessitent adaptation pour Linux (compatibilité à tester)
