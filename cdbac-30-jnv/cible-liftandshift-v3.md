# Architecture AWS Cible - Lift & Shift CDBAC (Version 3 - Technique Pure)

**Banque Nationale du Canada - Migration Minimale**

---

## Contexte

Migration Lift & Shift du système CDBAC depuis AIX/Sybase vers AWS EC2 avec **changements minimaux**. Réplication 1:1 de l'architecture existante.

---

## 1. Infrastructure AWS

### 1.1 Réseau

**VPC**
- CIDR : 10.x.x.x/16
- 2 Availability Zones (AZ-1, AZ-2)
- Sous-réseaux privés : 10.x.1.0/24 (AZ-1), 10.x.2.0/24 (AZ-2)

**Connectivité On-Premise**
- AWS Direct Connect (1 Gbps) ou VPN Site-to-Site
- Transit Gateway (optionnel, si multiple VPCs)

**Sécurité Réseau**
- Security Group Application : Ports nécessaires depuis on-premise + vers DB
- Security Group Database : Port 5000 (Sybase) depuis Application uniquement
- Network ACLs : Par défaut (allow all dans VPC)

---

### 1.2 Compute

#### EC2 - Serveur Application CDBAC

**Instance**
- Type : **c6i.2xlarge** (8 vCPUs, 16 GiB RAM)
- OS : **RHEL 8** ou Amazon Linux 2023
- Placement : Sous-réseau privé AZ-1
- Haute disponibilité : Instance identique en AZ-2 (standby)

**Fonctions**
- Scripts KornShell/Bash (150 scripts)
- Scripts SQR/SQT (Compiled SQL/SCI)
- TIF Loader
- Réception fichiers (15 fichiers/jour, max 4.5 GB)

**Stockage Local (EBS)**
- Volume root : gp3, 50 GB (OS + applications)
- Volume data : gp3, 500 GB (fichiers transactionnels)

#### EC2 - Base de Données Sybase ASE 16.0 SP2

**Instance**
- Type : **r6i.2xlarge** (8 vCPUs, 64 GiB RAM)
- OS : **RHEL 8** (compatibilité Sybase)
- Placement : Sous-réseau privé AZ-1 (même AZ que application)
- Haute disponibilité : Instance identique en AZ-2 (réplication Sybase native)

**Sybase ASE**
- Version : **16.0 SP2** (identique à actuel)
- Configuration : Réplication configuration AIX existante
- Stored Procedures : Migration sans modification

**Stockage Database (EBS)**
- Volume data : **io2**, 100 GB, 10,000 IOPS (données Sybase)
- Volume log : **io2**, 50 GB, 5,000 IOPS (transaction logs)
- Volume tempdb : gp3, 50 GB (base temporaire)

---

### 1.3 Stockage

**Amazon S3 (Staging)**
- Bucket : cdbac-staging-files
- Usage : Réception fichiers depuis on-premise (SIS OSS, AS400)
- Lifecycle : Suppression après 7 jours

**EBS Snapshots**
- Fréquence : Quotidien (automatique)
- Rétention : 30 jours
- Copie cross-region : Optionnel (DR)

---

### 1.4 Services AWS Minimaux

**AWS Systems Manager**
- Session Manager : Accès instances (pas de SSH direct)
- Patch Manager : Gestion patches OS

**Amazon CloudWatch**
- Métriques : CPU, RAM, disque, réseau
- Logs : Application, Sybase, système
- Alarmes : CPU >80%, disque >85%, erreurs critiques

**AWS Backup**
- Backup Plan : Snapshots EBS quotidiens
- Rétention : 30 jours

---

## 2. Flux de Données

### 2.1 Entrants (On-Premise → AWS)

```
Control-M (on-premise) 
  → Direct Connect/VPN 
  → EC2 Application (déclenchement jobs via SSH/API)

SIS OSS 
  → Direct Connect/VPN 
  → EC2 Application (fichiers TIF via SFTP/NFS)

AS400 → MFT (on-premise) 
  → Direct Connect/VPN 
  → EC2 Application (fichiers via SFTP/NFS)
```

**Note** : Pas de AWS Transfer Family, réception directe sur EC2 (comme actuellement)

### 2.2 Internes AWS

```
EC2 Application 
  ↔ EC2 Sybase Database (port 5000, même AZ)

EC2 Instances 
  → CloudWatch (métriques, logs)

EBS Volumes 
  → AWS Backup (snapshots quotidiens)
```

### 2.3 Sortants (AWS → On-Premise)

```
EC2 Application 
  → Direct Connect/VPN 
  → SmartStream (SMS GL)
  → GEAC (LOB GL)
  → MIDAS
  → DWH
```

---

## 3. Architecture Haute Disponibilité

### Configuration Active-Standby

**AZ-1 (Production)**
- EC2 Application (active)
- EC2 Sybase Database (active)

**AZ-2 (Standby)**
- EC2 Application (standby, arrêtée ou running)
- EC2 Sybase Database (standby, réplication Sybase)

**Failover**
- Manuel ou automatisé (scripts)
- Redirection DNS/IP vers AZ-2
- RTO : 2-4 heures
- RPO : 1 heure (réplication Sybase)

---

## 4. Sécurité

**Chiffrement**
- EBS : Chiffrement activé (KMS default key)
- Transit : TLS 1.2+ (Direct Connect non chiffré par défaut)

**Accès**
- IAM Roles : Attachés aux instances EC2
- Session Manager : Accès instances sans SSH public
- Security Groups : Règles minimales (principe moindre privilège)

**Audit**
- CloudTrail : Activé (logs API AWS)
- VPC Flow Logs : Optionnel

---

## 5. Migration

### Approche

**AWS Application Migration Service (MGN)**
- Installation agent sur serveur AIX source
- Réplication continue vers AWS
- Tests sur instances cibles
- Cutover final (fenêtre maintenance)

**Étapes**
1. Setup infrastructure AWS (VPC, subnets, security groups)
2. Installation agent MGN sur serveur AIX
3. Réplication serveur application + database
4. Tests fonctionnels en environnement test AWS
5. Cutover production (arrêt AIX, démarrage EC2)
6. Validation post-migration

**Durée estimée** : 2-3 mois

---

## 6. Schéma Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         ON-PREMISE                              │
│                                                                 │
│  Control-M    SIS OSS    AS400 → MFT                          │
│      │           │          │                                   │
└──────┼───────────┼──────────┼───────────────────────────────────┘
       │           │          │
       │      Direct Connect / VPN
       │           │          │
┌──────┼───────────┼──────────┼───────────────────────────────────┐
│      │           │          │         AWS VPC                   │
│      ▼           ▼          ▼                                   │
│  ┌─────────────────────────────────┐                           │
│  │   EC2 Application (AZ-1)        │                           │
│  │   - KornShell Scripts           │                           │
│  │   - SQR/SQT                     │◄──────┐                   │
│  │   - TIF Loader                  │       │                   │
│  │   - EBS gp3 (500 GB)            │       │                   │
│  └─────────────┬───────────────────┘       │                   │
│                │                            │                   │
│                │ Port 5000                  │                   │
│                ▼                            │                   │
│  ┌─────────────────────────────────┐       │                   │
│  │   EC2 Sybase ASE 16.0 (AZ-1)   │       │                   │
│  │   - r6i.2xlarge (64 GB RAM)     │       │                   │
│  │   - EBS io2 (100 GB, 10K IOPS)  │       │                   │
│  │   - Stored Procedures           │       │                   │
│  └─────────────┬───────────────────┘       │                   │
│                │                            │                   │
│                │                    ┌───────┴────────┐          │
│                │                    │   CloudWatch   │          │
│                │                    │   AWS Backup   │          │
│                │                    └────────────────┘          │
│                │                                                │
│  ┌─────────────┴───────────────────┐  (Standby AZ-2)          │
│  │   Instances Standby (AZ-2)      │                           │
│  │   - Application (standby)       │                           │
│  │   - Sybase (réplication)        │                           │
│  └─────────────────────────────────┘                           │
│                                                                 │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                Direct Connect / VPN
                      │
┌─────────────────────┴───────────────────────────────────────────┐
│                    ON-PREMISE (Cibles)                          │
│                                                                 │
│  SmartStream    GEAC    MIDAS    DWH                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 7. Dimensionnement

### Instances EC2

| Composant | Type | vCPU | RAM | Stockage | Justification |
|-----------|------|------|-----|----------|---------------|
| Application | c6i.2xlarge | 8 | 16 GB | 550 GB (gp3) | Traitement 150 scripts |
| Database | r6i.2xlarge | 8 | 64 GB | 200 GB (io2) | Sybase ASE, 60 GB data |

### Stockage EBS

| Volume | Type | Taille | IOPS | Throughput | Usage |
|--------|------|--------|------|------------|-------|
| App Root | gp3 | 50 GB | 3,000 | 125 MB/s | OS |
| App Data | gp3 | 500 GB | 3,000 | 125 MB/s | Fichiers |
| DB Data | io2 | 100 GB | 10,000 | 500 MB/s | Sybase data |
| DB Log | io2 | 50 GB | 5,000 | 250 MB/s | Transaction logs |
| DB Temp | gp3 | 50 GB | 3,000 | 125 MB/s | Tempdb |

---

## 8. Coûts Estimés (Région us-east-1)

**Compute (On-Demand)**
- 2x c6i.2xlarge : $250/mois
- 2x r6i.2xlarge : $500/mois

**Stockage**
- EBS io2 (200 GB, 15K IOPS) : $300/mois
- EBS gp3 (650 GB) : $55/mois
- Snapshots (500 GB) : $25/mois

**Réseau**
- Direct Connect (1 Gbps) : $300/mois
- Transfert données : Variable

**Services**
- CloudWatch : $30/mois
- AWS Backup : $25/mois

**Total : ~$1,500/mois (On-Demand)**
**Avec Reserved Instances (1 an) : ~$1,000/mois (-35%)**

---

## 9. Changements par Rapport à Infrastructure Actuelle

### Changements Minimaux

✅ **Aucun changement applicatif** : Scripts KSH, SQR/SQT identiques  
✅ **Aucun changement Sybase** : Version 16.0 SP2, stored procedures identiques  
✅ **Aucun changement flux** : Control-M, MFT, systèmes cibles inchangés  
✅ **Migration OS** : AIX → Linux (compatibilité scripts à valider)

### Différences Infrastructure

| Composant | Actuel (AIX) | Cible (AWS) |
|-----------|--------------|-------------|
| Serveur | AIX 7.2 physique | EC2 Linux (c6i.2xlarge) |
| Database | Sybase ASE 16.0 SP2 | Sybase ASE 16.0 SP2 (EC2 r6i.2xlarge) |
| Stockage | Local AIX | EBS (gp3 + io2) |
| Monitoring | Dynatrace, CloudWatch | CloudWatch |
| Backup | Backup AIX | AWS Backup (EBS snapshots) |
| Réseau | LAN on-premise | Direct Connect/VPN |

---

## 10. Plan de Migration

### Phase 1 : Préparation (3-4 semaines)
- Setup VPC, subnets, security groups
- Configuration Direct Connect/VPN
- Installation Sybase ASE sur EC2 (test)
- Validation compatibilité scripts AIX → Linux

### Phase 2 : Migration Test (4-6 semaines)
- Réplication serveur AIX via AWS MGN
- Restauration backup Sybase sur EC2
- Tests fonctionnels (150 scripts, TIF Loader)
- Tests performance (fichiers 4.5 GB)
- Ajustements configuration

### Phase 3 : Cutover Production (1 semaine)
- Réplication finale (AWS MGN)
- Fenêtre maintenance (weekend)
- Arrêt serveur AIX
- Démarrage instances EC2 AWS
- Validation traitement quotidien
- Rollback si problème

### Phase 4 : Stabilisation (2-4 semaines)
- Monitoring intensif
- Ajustements performance
- Documentation
- Formation équipes

