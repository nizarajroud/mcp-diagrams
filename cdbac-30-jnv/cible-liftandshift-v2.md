# Architecture AWS Cible - Option 1 : Lift & Shift CDBAC (Version 2 - Ajustée)

**Banque Nationale du Canada - Infrastructure EC2**

---

## Contexte du projet

Architecture cible AWS pour le système CDBAC (système de paramétrisation du Grand Livre) de la Banque Nationale du Canada. Infrastructure migrée depuis Unix AIX avec base de données Sybase ASE. Stratégie Lift & Shift : Conservation de l'architecture existante sur infrastructure EC2 avec optimisations AWS.

---

## 1. Composants On-Premise (Sources)

### Systèmes sources

- **Control-M Scheduler (V0225)** : Orchestration et déclenchement des traitements quotidiens
- **SIS OSS** : Source de fichiers TIF (Transaction Interface Files) des marchés financiers, envoi direct quotidien
- **AS400** : Source de fichiers (sidecar, positions Murex, réconciliation DAS)
- **MFT (Managed File Transfer) Platform** : Plateforme de transfert sécurisé, point central de réception des fichiers AS400

### Systèmes consommateurs

- **SmartStream (SMS GL)** : Grand Livre FBN
- **GEAC (LOB GL)** : Grand Livre BNC
- **MIDAS** : Système de reporting
- **DWH (Data Warehouse)** : Entrepôt de données

---

## 2. Infrastructure AWS

### 2.1 Connectivité Hybride (Recommandations AWS)

**Connexion Principale - AWS Direct Connect :**
- **Configuration recommandée** : Connexion dédiée 1 Gbps ou 10 Gbps selon volumétrie
- **Haute disponibilité** : Déploiement dans 2 emplacements Direct Connect distincts (protection contre défaillance complète d'un site)
- **Direct Connect Gateway** : Accès à plusieurs régions AWS si nécessaire
- **MACsec** : Chiffrement au niveau liaison pour connexions dédiées haute bande passante

**Connexion Backup - AWS Site-to-Site VPN :**
- **VPN IPsec** : Connexion de secours pour continuité de service
- **Transit Gateway** : Point central pour gérer VPN et Direct Connect
- **Private IP VPN** : Utilisation d'adresses IP privées (RFC1918/RFC6598) via Direct Connect transit VIF pour sécurité renforcée

**Architecture réseau AWS :**
- **VPC principal** : Sous-réseaux privés dans 3 Availability Zones minimum (haute disponibilité)
- **Security Groups** : Contrôle d'accès granulaire par instance (principe du moindre privilège)
- **Network ACLs** : Sécurité réseau au niveau des sous-réseaux (défense en profondeur)
- **VPC Flow Logs** : Journalisation du trafic réseau pour audit et sécurité

---

### 2.2 Couche Compute

#### Instance EC2 - Serveur d'application CDBAC

**Configuration recommandée :**
- **Type d'instance** : c7i.4xlarge ou c6i.4xlarge (compute-optimized)
  - c7i.4xlarge : 16 vCPUs, 32 GiB RAM (dernière génération, meilleures performances)
  - c6i.4xlarge : 16 vCPUs, 32 GiB RAM (alternative coût/performance)
- **OS** : Amazon Linux 2023 ou RHEL 8/9 (migration depuis AIX Unix)
- **Placement** : Sous-réseau privé, réparti sur 2 AZ minimum
- **Haute disponibilité** : Instance secondaire en standby (warm standby ou pilot light)

**Fonctions :**
- Hébergement des scripts SQR/SQT (migration depuis Sybase)
- Hébergement des scripts KornShell/Bash (migration depuis KSH88)
- Point de réception des fichiers TIF et autres fichiers sources
- Exécution du TIF Loader
- Traitement de 15 fichiers quotidiens (certains jusqu'à 4.5 GB)

**Optimisations :**
- **EBS-optimized** : Activé par défaut sur instances c6i/c7i
- **Enhanced Networking** : Activé pour bande passante réseau élevée
- **Nitro System** : Performances réseau et stockage améliorées

#### Instance EC2 - Base de données Sybase ASE

**Configuration recommandée (basée sur documentation AWS pour SAP ASE) :**
- **Type d'instance** : r7i.4xlarge ou r6i.4xlarge (memory-optimized)
  - r7i.4xlarge : 16 vCPUs, 128 GiB RAM, 33,240 SAPS (dernière génération)
  - r6i.4xlarge : 16 vCPUs, 128 GiB RAM, 24,506 SAPS (alternative)
- **Justification** : Sybase ASE nécessite mémoire importante pour cache et transactions
- **OS** : RHEL 8/9 ou SLES (compatibilité Sybase ASE 16.0)
- **Placement** : Sous-réseau privé, même AZ que serveur application (latence minimale)
- **Haute disponibilité** : Instance secondaire avec réplication Sybase native

**Caractéristiques :**
- **Always-on memory encryption** : Chiffrement mémoire natif sur r6i/r7i
- **EBS-optimized** : Bande passante dédiée pour stockage
- **Nitro System** : Performances I/O optimisées pour bases de données

---

### 2.3 Couche Stockage (Recommandations AWS)

#### Volumes EBS pour Base de données Sybase

**Configuration recommandée :**
- **Type** : io2 Block Express (si instance compatible) ou io2
  - **Durabilité** : 99.999% (vs 99.8-99.9% pour gp3)
  - **IOPS provisionnées** : 20,000-32,000 IOPS (selon charge)
  - **Throughput** : 500-1,000 MiB/s
  - **Ratio** : Jusqu'à 500:1 IOPS/GiB pour io2
- **Capacité** : 100 GB (base actuelle ~60 GB + croissance)
- **Latence** : Sub-milliseconde pour io2, <500μs pour io2 Block Express
- **Multi-Attach** : Option pour cluster Sybase si nécessaire

**Justification :** Workload base de données nécessite IOPS consistantes et latence prévisible

#### Volumes EBS pour Serveur Application

**Configuration recommandée :**
- **Type** : gp3 (General Purpose SSD)
  - **Baseline** : 3,000 IOPS, 125 MiB/s (sans burst, performance constante)
  - **Provisionnement indépendant** : IOPS et throughput ajustables sans changer taille
  - **Coût** : 20% moins cher que gp2 à performance équivalente
- **Capacité OS** : 50 GB (système et applications)
- **Capacité données** : 500 GB (fichiers transactionnels quotidiens)
- **Scalabilité** : Augmentation en ligne sans interruption

**Alternative pour gros fichiers (4.5 GB) :**
- **RAID 0** : Striping de 2-4 volumes gp3 pour throughput agrégé
  - Exemple : 4 x gp3 (250 GB) = 12,000 IOPS, 500 MiB/s
  - **Attention** : Perte d'un volume = perte totale (acceptable si données répliquées)

#### Amazon EFS (Elastic File System) - Optionnel

**Configuration recommandée :**
- **Type** : EFS Standard (si partage fichiers nécessaire entre instances)
- **Performance Mode** : General Purpose (latence faible)
- **Throughput Mode** : Elastic (ajustement automatique)
- **Use case** : Partage de fichiers entre instances application/database, ou stockage archives

**Alternative :**
- **Amazon FSx for NetApp ONTAP** : Si fonctionnalités NAS avancées requises (snapshots, clones)

---

### 2.4 Services Managés AWS

#### AWS Transfer Family (Remplacement MFT on-premise)

**Configuration recommandée :**
- **Protocoles** : SFTP, FTPS (compatibilité avec sources existantes)
- **Stockage** : Amazon S3 (réception fichiers AS400, SIS OSS)
- **Identity Provider** : AWS Secrets Manager ou Active Directory
- **VPC Endpoint** : Déploiement dans VPC privé (sécurité)
- **Workflow** : Automatisation post-transfert (validation, déplacement vers EC2)

**Avantages :**
- Service managé (pas de serveur MFT à maintenir)
- Haute disponibilité native
- Intégration CloudWatch pour monitoring
- Chiffrement en transit et au repos

#### Amazon EventBridge Scheduler (Alternative Control-M)

**Configuration recommandée :**
- **Schedules** : Cron expressions pour jobs quotidiens (lundi-vendredi)
- **Targets** : AWS Systems Manager Run Command (exécution scripts sur EC2)
- **Retry Policy** : 3 tentatives avec délai exponentiel
- **Dead Letter Queue** : SQS pour échecs persistants
- **Monitoring** : CloudWatch Logs et métriques

**Avantages :**
- Serverless (pas d'infrastructure à gérer)
- Scalabilité automatique
- Intégration native avec 200+ services AWS
- Coût : 14 millions invocations/mois gratuites

**Note :** Si Control-M reste on-premise, connexion via Direct Connect/VPN pour déclencher jobs AWS

#### AWS Systems Manager

**Fonctionnalités utilisées :**
- **Session Manager** : Accès sécurisé aux instances sans SSH/RDP
- **Patch Manager** : Gestion automatisée des patches OS
- **Run Command** : Exécution de scripts à distance (déclenchés par EventBridge)
- **Parameter Store** : Stockage sécurisé des paramètres de configuration
- **Maintenance Windows** : Planification des maintenances

#### Amazon CloudWatch

**Configuration recommandée :**
- **Métriques** : CPU, mémoire, disque, réseau (instances EC2)
- **Logs** : Centralisation logs application, Sybase, système
- **Alarmes** : Seuils critiques (CPU >80%, disque >85%, erreurs application)
- **Dashboards** : Vue consolidée de la santé du système
- **CloudWatch Agent** : Installation sur instances pour métriques détaillées

#### AWS Backup (Stratégie de sauvegarde)

**Configuration recommandée :**
- **Backup Plans** : Politiques automatisées par tags
  - **Base de données** : Snapshots quotidiens, rétention 35 jours
  - **Application** : Snapshots quotidiens, rétention 7 jours
  - **Mensuel** : Rétention 12 mois (conformité)
- **Backup Vault** : Chiffrement KMS, Vault Lock (WORM) pour conformité
- **Cross-Region Backup** : Copie dans région secondaire (disaster recovery)
- **Restore Testing** : Tests automatisés de restauration mensuels

**Alternative/Complément :**
- **EBS Snapshots** : Snapshots incrémentaux automatiques
- **Data Lifecycle Manager** : Automatisation création/suppression snapshots

#### AWS Secrets Manager

**Configuration recommandée :**
- **Stockage** : Credentials Sybase, comptes applicatifs, clés API
- **Rotation automatique** : Rotation passwords tous les 90 jours
- **Chiffrement** : AWS KMS (Customer Managed Key)
- **Accès** : IAM policies granulaires par instance/rôle

---

## 3. Flux de Données

### 3.1 Flux Entrants (Sources externes on-premise → AWS)

**Control-M (0225) → AWS :**
- **Méthode 1** : Control-M reste on-premise, déclenche jobs via AWS Systems Manager Run Command (API via Direct Connect)
- **Méthode 2** : Migration vers EventBridge Scheduler (recommandé long terme)

**SIS OSS → AWS Transfer Family → S3 → EC2 CDBAC :**
- SIS OSS envoie fichiers TIF via SFTP vers AWS Transfer Family
- Transfer Family stocke dans S3 bucket (zone staging)
- EventBridge déclenche workflow : validation → copie vers EC2 (EBS)
- TIF Loader traite fichiers depuis EBS local

**AS400 → MFT Platform → AWS Transfer Family → S3 → EC2 CDBAC :**
- AS400 envoie fichiers (sidecar, Murex, réconciliation) vers MFT on-premise
- MFT transfère vers AWS Transfer Family via SFTP/FTPS (Direct Connect)
- Workflow identique : S3 → EventBridge → EC2

**Alternative (si MFT reste on-premise) :**
- MFT on-premise → Direct Connect → EC2 CDBAC (transfert direct)

### 3.2 Flux Internes AWS

**EC2 Application Server ↔ EC2 Sybase Database :**
- Connexion TCP/IP via Security Groups (port Sybase 5000)
- Placement dans même AZ (latence <1ms)
- Enhanced Networking pour bande passante élevée

**EC2 instances → CloudWatch :**
- CloudWatch Agent : Métriques système (CPU, RAM, disque)
- Logs : Application, Sybase, système (via CloudWatch Logs)
- Fréquence : Métriques toutes les 1 minute (detailed monitoring)

**EBS Volumes → AWS Backup / EBS Snapshots :**
- Snapshots automatiques quotidiens (fenêtre de maintenance)
- Snapshots incrémentaux (seuls blocs modifiés)
- Copie cross-region pour DR

### 3.3 Flux Sortants (AWS → Systèmes consommateurs on-premise)

**EC2 CDBAC → SmartStream (SMS GL) :**
- Écritures Grand Livre FBN via Direct Connect
- Protocole : SFTP ou API REST (selon SmartStream)

**EC2 CDBAC → GEAC (LOB GL) :**
- Écritures Grand Livre BNC via Direct Connect
- Protocole : Fichiers plats ou API

**EC2 CDBAC → MIDAS :**
- Rapports et données de reporting via Direct Connect
- Format : CSV, XML ou API

**EC2 CDBAC → DWH :**
- Données pour entrepôt via Direct Connect
- Option : AWS Database Migration Service (DMS) pour réplication continue

---

## 4. Zones de Sécurité

### 4.1 Zone On-Premise

**Composants :**
- Control-M (ou migré vers EventBridge)
- MFT Platform (ou migré vers AWS Transfer Family)
- SIS OSS
- AS400
- Systèmes consommateurs (SmartStream, GEAC, MIDAS, DWH)

**Sécurité :**
- Firewall on-premise
- Connexion chiffrée vers AWS (Direct Connect + MACsec ou VPN IPsec)

### 4.2 Zone AWS VPC

**Architecture multi-couches :**

**Sous-réseaux publics (optionnel) :**
- NAT Gateway (accès internet sortant pour instances privées)
- Application Load Balancer (si accès web nécessaire)

**Sous-réseaux privés (3 AZ) :**
- EC2 Application Server (AZ-1, AZ-2)
- EC2 Sybase Database (AZ-1, AZ-2)
- AWS Transfer Family Endpoints (VPC mode)

**Sécurité :**
- **Security Groups** : Règles granulaires par instance
  - App Server : Autoriser trafic depuis Transfer Family, vers Sybase
  - Database : Autoriser uniquement App Server (port 5000)
- **Network ACLs** : Règles stateless au niveau sous-réseau
- **VPC Flow Logs** : Audit complet du trafic
- **AWS WAF** : Protection API Gateway (si utilisé)
- **AWS Shield Standard** : Protection DDoS (inclus)

**Chiffrement :**
- **En transit** : TLS 1.2+ pour toutes connexions
- **Au repos** : 
  - EBS : Chiffrement KMS (Customer Managed Key)
  - S3 : SSE-KMS
  - Secrets Manager : KMS
  - RDS (si migration future) : KMS

**Conformité :**
- **AWS Config** : Audit configuration ressources
- **AWS CloudTrail** : Journalisation API calls
- **AWS Security Hub** : Vue consolidée sécurité
- **Amazon GuardDuty** : Détection menaces

---

## 5. Caractéristiques Opérationnelles

### 5.1 Volume de traitement

- **Fréquence** : Quotidienne, lundi-vendredi
- **Nombre de fichiers** : 15 fichiers par jour
- **Taille maximale** : 4.5 GB par fichier
- **Volumétrie quotidienne** : ~25 GB/jour
- **Fenêtre de traitement** : 6h-18h (à confirmer)

### 5.2 Volumétrie base de données

- **CDBAC actuel** : ~60 GB
- **Croissance projetée** : 20% par an
- **Projection 3 ans** : ~100 GB
- **Stockage fichiers 3 ans** : ~24 TB (avec compression/archivage)

### 5.3 Haute Disponibilité et Disaster Recovery

**RTO (Recovery Time Objective) :**
- **Cible** : 4 heures (à confirmer avec métier)
- **Stratégie** : Warm Standby (instance secondaire en standby)

**RPO (Recovery Point Objective) :**
- **Cible** : 1 heure (à confirmer avec métier)
- **Stratégie** : Snapshots EBS toutes les heures + réplication Sybase

**Architecture Multi-AZ :**
- Instances réparties sur 2-3 AZ
- EBS snapshots répliqués automatiquement
- Direct Connect dans 2 emplacements

**Disaster Recovery (DR) :**
- **Région secondaire** : Copie snapshots cross-region (AWS Backup)
- **Stratégie** : Pilot Light (infrastructure minimale en région DR)
- **Activation DR** : Restauration snapshots + redirection DNS/réseau

### 5.4 Monitoring et Alerting

**Métriques clés :**
- CPU, mémoire, disque, réseau (instances EC2)
- IOPS, throughput, latence (volumes EBS)
- Durée traitement fichiers TIF
- Erreurs application et base de données
- Disponibilité services (uptime)

**Alertes critiques :**
- CPU >80% pendant 5 minutes
- Disque >85%
- Échec traitement fichier TIF
- Échec backup
- Latence réseau >10ms

**Dashboards :**
- Vue temps réel (CloudWatch Dashboard)
- Rapports hebdomadaires/mensuels
- Métriques SLA

---

## 6. Approche Architecture et Migration

### 6.1 Stratégie : Lift & Shift (Rehost)

**Principes :**
- Conservation de l'architecture existante
- Réplication de l'environnement AIX Unix vers Linux sur EC2
- Sybase ASE maintenu tel quel sur EC2 (pas de migration vers RDS)
- Modifications minimales du code applicatif

**Avantages :**
- Migration rapide (3-6 mois)
- Risque réduit (pas de refactoring)
- Coût initial maîtrisé
- Validation métier simplifiée

**Limitations :**
- Ne tire pas pleinement parti du cloud (scalabilité, services managés)
- Maintenance OS et Sybase à gérer
- Optimisations futures nécessaires (Replatform/Refactor)

### 6.2 Outils de Migration AWS

**AWS Application Migration Service (AWS MGN) :**
- Réplication block-level depuis serveur AIX
- RPO quasi-temps réel (continuous data replication)
- RTO minutes (cutover rapide)
- Test non-disruptif (instances de test)

**Processus :**
1. Installation agent AWS MGN sur serveur AIX source
2. Réplication continue vers AWS (staging area)
3. Tests sur instances cibles (validation application)
4. Cutover final (fenêtre de maintenance)

**AWS Database Migration Service (DMS) - Optionnel :**
- Si migration Sybase vers RDS PostgreSQL/MySQL envisagée (phase 2)
- Réplication continue avec CDC (Change Data Capture)
- Validation données (data validation)

### 6.3 Phases de Migration

**Phase 1 : Préparation (4-6 semaines)**
- Audit infrastructure actuelle (inventaire, dépendances)
- Dimensionnement instances EC2 (sizing)
- Design architecture AWS (VPC, sous-réseaux, sécurité)
- Setup Direct Connect / VPN
- Formation équipes

**Phase 2 : Environnement de Test (6-8 semaines)**
- Déploiement infrastructure AWS (IaC avec Terraform/CloudFormation)
- Migration serveur application (AWS MGN)
- Migration base de données Sybase (backup/restore ou AWS MGN)
- Tests fonctionnels et performance
- Ajustements configuration

**Phase 3 : Environnement de Production (4-6 semaines)**
- Réplication production (AWS MGN)
- Tests de charge et stress
- Plan de cutover détaillé
- Cutover production (fenêtre de maintenance)
- Validation post-migration
- Hypercare (2-4 semaines)

**Phase 4 : Optimisation (continue)**
- Monitoring et tuning performance
- Optimisation coûts (Reserved Instances, Savings Plans)
- Automatisation (CI/CD, IaC)
- Roadmap modernisation (Replatform vers RDS, Refactor vers serverless)

---

## 7. Estimation Coûts (Indicatif)

**Compute :**
- 2x c7i.4xlarge (application) : ~$1,200/mois (On-Demand)
- 2x r7i.4xlarge (database) : ~$2,000/mois (On-Demand)
- **Optimisation** : Reserved Instances 1 an = -40%, 3 ans = -60%

**Stockage :**
- EBS io2 (200 GB, 20,000 IOPS) : ~$400/mois
- EBS gp3 (1 TB) : ~$80/mois
- S3 Standard (staging, 100 GB) : ~$3/mois
- Snapshots (500 GB) : ~$25/mois

**Réseau :**
- Direct Connect (1 Gbps) : ~$300/mois (port) + transfert données
- VPN Site-to-Site : ~$40/mois (backup)
- Transfert données sortantes : ~$0.09/GB (variable selon volume)

**Services Managés :**
- AWS Transfer Family : ~$200/mois (SFTP endpoint) + transfert
- AWS Backup : ~$50/mois (stockage backups)
- CloudWatch : ~$50/mois (logs, métriques)
- Systems Manager : Gratuit (fonctionnalités de base)
- EventBridge Scheduler : Gratuit (sous 14M invocations/mois)

**Total estimé : $4,000-5,000/mois (On-Demand)**
**Avec Reserved Instances : $2,500-3,500/mois**

**Note :** Estimation indicative, coûts réels dépendent de l'utilisation, région AWS, et optimisations.

---

## 8. Recommandations Clés (Basées sur Documentation AWS)

### 8.1 Connectivité

✅ **Déployer Direct Connect dans 2 emplacements** (haute résilience)  
✅ **Utiliser VPN Site-to-Site comme backup** (continuité de service)  
✅ **Activer MACsec sur Direct Connect** (chiffrement liaison)  
✅ **Configurer Private IP VPN via Transit Gateway** (sécurité renforcée)

### 8.2 Compute et Stockage

✅ **Utiliser instances dernière génération** (c7i, r7i) pour meilleures performances  
✅ **Déployer io2 pour Sybase** (durabilité 99.999%, latence prévisible)  
✅ **Utiliser gp3 pour application** (coût optimisé, performance constante)  
✅ **Activer EBS encryption** (chiffrement KMS obligatoire)  
✅ **Considérer RAID 0 pour gros fichiers** (si throughput insuffisant)

### 8.3 Haute Disponibilité

✅ **Déployer sur 3 AZ minimum** (résilience aux pannes)  
✅ **Configurer instance secondaire en warm standby** (RTO <4h)  
✅ **Automatiser snapshots EBS** (AWS Backup, rétention 35 jours)  
✅ **Copier snapshots cross-region** (disaster recovery)  
✅ **Tester restaurations mensuellement** (validation DR)

### 8.4 Sécurité

✅ **Appliquer principe du moindre privilège** (IAM, Security Groups)  
✅ **Chiffrer toutes les données** (en transit TLS 1.2+, au repos KMS)  
✅ **Activer VPC Flow Logs** (audit réseau)  
✅ **Utiliser Secrets Manager** (gestion credentials)  
✅ **Activer CloudTrail** (audit API calls)  
✅ **Configurer AWS Config** (conformité)

### 8.5 Opérations

✅ **Migrer MFT vers AWS Transfer Family** (service managé, HA native)  
✅ **Évaluer EventBridge Scheduler** (alternative Control-M long terme)  
✅ **Utiliser Systems Manager** (gestion patches, accès sécurisé)  
✅ **Centraliser logs dans CloudWatch** (troubleshooting, audit)  
✅ **Créer dashboards CloudWatch** (visibilité temps réel)

### 8.6 Migration

✅ **Utiliser AWS Application Migration Service** (réplication continue, RTO minutes)  
✅ **Tester en environnement non-prod** (validation avant cutover)  
✅ **Planifier fenêtre de maintenance** (cutover production)  
✅ **Prévoir plan de rollback** (retour arrière si problème)  
✅ **Hypercare post-migration** (support renforcé 2-4 semaines)

### 8.7 Optimisation Coûts

✅ **Acheter Reserved Instances** (économies 40-60%)  
✅ **Utiliser Savings Plans** (flexibilité + économies)  
✅ **Activer Cost Explorer** (analyse coûts)  
✅ **Configurer budgets et alertes** (contrôle dépenses)  
✅ **Réviser sizing régulièrement** (rightsizing instances)

---

## 9. Roadmap Post-Migration (Modernisation)

### Phase 1 : Stabilisation (0-6 mois)
- Monitoring et tuning performance
- Optimisation coûts (RI, Savings Plans)
- Documentation et formation équipes

### Phase 2 : Optimisation (6-12 mois)
- Migration MFT vers AWS Transfer Family
- Migration Control-M vers EventBridge Scheduler
- Automatisation backups et DR
- Implémentation CI/CD

### Phase 3 : Modernisation (12-24 mois)
- **Replatform** : Migration Sybase vers Amazon RDS for PostgreSQL/MySQL
- **Refactor** : Containerisation application (ECS/EKS)
- **Serverless** : Lambda pour traitements légers
- **Data Lake** : S3 + Athena pour analytics

---

## 10. Références AWS

**Documentation consultée :**
- AWS Prescriptive Guidance - Migrate SAP ASE to EC2
- AWS Well-Architected Framework - Hybrid Networking Lens
- AWS Direct Connect Resiliency Recommendations
- AWS Application Migration Service Best Practices
- Amazon EBS Volume Types for Database Workloads
- AWS Backup - Automated Backup Strategies
- AWS Transfer Family - Managed File Transfer
- Amazon EventBridge Scheduler Documentation

**Retour d'expérience :**
- Migration Sybase ASE vers EC2 (secteur financier)
- Lift & Shift AIX vers Linux EC2 (secteur bancaire)
- Hybrid connectivity avec Direct Connect (haute disponibilité)

---

**Version** : 2.0  
**Date** : 2026-02-02  
**Auteur** : Architecture AWS - Migration CDBAC  
**Statut** : Recommandations ajustées basées sur documentation AWS officielle
