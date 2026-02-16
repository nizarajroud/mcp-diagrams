**Objectif**: Créer un diagramme d'architecture AWS pour la modernisation du système CDBAC de la Banque Nationale du Canada.

---

## **INSTRUCTIONS CRITIQUES POUR GRAPHVIZ - CONFIGURATION TECHNIQUE**

Le serveur MCP doit utiliser les attributs Graphviz suivants dans le code Python du diagramme :

```python
graph_attr = {
    "fontsize": "40",
    "dpi": "300",
    "bgcolor": "white"
}

node_attr = {
    "fontsize": "16",
    "width": "3.0",
    "height": "3.0",
    "fontname": "Arial",
    "fontcolor": "#000000"
}

edge_attr = {
    "fontsize": "14",
    "fontname": "Arial",
    "fontcolor": "#000000",
    "penwidth": "2.5"
}

with Diagram("CDBAC Modernization - Architecture AWS", 
             show=False, 
             direction="LR",
             graph_attr=graph_attr,
             node_attr=node_attr,
             edge_attr=edge_attr,
             outformat="png"):
    # Diagramme ici
```

**Paramètres OBLIGATOIRES - Valeurs définitives:**
- `graph_attr["fontsize"]`: **"40"** (titre principal du diagramme)
- `node_attr["fontsize"]`: **"16"** (libellés des services AWS - lisible à 100% zoom)
- `edge_attr["fontsize"]`: **"14"** (libellés des connexions/flux)
- `graph_attr["dpi"]`: **"300"** (résolution haute définition)
- `direction`: **"LR"** (Left to Right - disposition horizontale)
- `node_attr["width"]`: **"3.0"** (largeur icônes en pouces Graphviz)
- `node_attr["height"]`: **"3.0"** (hauteur icônes en pouces Graphviz)
- `edge_attr["penwidth"]`: **"2.5"** (épaisseur des flèches pour visibilité)
- `fontname`: **"Arial"** (police sans-serif standard)
- `fontcolor`: **"#000000"** (noir pur pour contraste maximal)

**Note technique**: À 300 DPI, une icône de 3.0×3.0 pouces = 900×900 pixels, garantissant une excellente lisibilité.

---

## **COUCHE 1 - SOURCES DE DONNÉES (On-Premise/Externe)**

### Composants externes:
- **AS400 (Mainframe)** transmettant via MFT: 
  - Fichiers Sidecar
  - Position Murex
  - Réconciliation DAS
  - Volumétrie: 4.5+ GB par fichier
  
- **SIS OSS** (Système source) envoyant fichiers TIF directement
  - SLA critique: 23h00
  
- **Control-M V21-201** (déjà hébergé sur AWS)
  - Orchestration des traitements quotidiens
  - Fenêtres: 22h-03h et 06h-09h

### Connectivité: 
- **AWS Direct Connect** (solution principale recommandée pour débit stable)
- VPN Site-to-Site (backup/failover)

---

## **COUCHE 2 - INGESTION (Landing Zone AWS)**

### Amazon S3 - Buckets structurés:
- **s3://cdbac-raw-input/** (zone d'atterrissage brute)
  - Sous-dossiers: /tif-files/ et /as400-files/
  - Lifecycle policy: vers S3 Intelligent-Tiering après 30 jours
  
- **s3://cdbac-processed/** (fichiers transformés post-ETL)

- **s3://cdbac-archive/** (archivage long terme avec S3 Glacier Deep Archive)

### AWS Transfer Family:
- Endpoint SFTP managé pour réception fichiers AS400
- Intégration directe avec S3
- Authentication via AWS Secrets Manager

### Amazon EventBridge:
- Déclenchement automatique sur événement S3 PutObject
- Orchestration des pipelines de traitement
- Intégration avec Control-M pour workflows hybrides

---

## **COUCHE 3 - TRANSFORMATION (ETL)**

### AWS Glue:
- **Glue Data Catalog**: 
  - Schémas TIF
  - Métadonnées AS400
  - Gestion versions
  
- **Glue Jobs** (PySpark/Python):
  - Job 1: TIF-Loader
  - Job 2: AS400-Sidecar-Processing
  - Job 3: Murex-Position-Processing
  - Job 4: DAS-Reconciliation
  - Job 5: GL-Transactions-Generation
  - Job 6: Balance-Calculations
  
- **Migration**: 150 scripts Shell existants vers Python/PySpark

### AWS Lambda:
- Validation format et intégrité fichiers
- Calculs légers et transformations simples
- Déclenchement notifications
- Configuration standard: 10GB RAM, timeout 15 minutes

### AWS Step Functions:
- Orchestration workflows complexes
- Gestion des dépendances inter-jobs
- Retry logic et error handling
- Visibilité état d'exécution en temps réel

---

## **COUCHE 4 - STOCKAGE DE DONNÉES**

### **SOLUTION RETENUE: Amazon RDS for SQL Server**

**Justification**: Compatibilité maximale avec migration Sybase existant, expertise équipe, outils Microsoft.

#### Configuration Production:
- **Engine**: SQL Server Enterprise Edition
- **Deployment**: Multi-AZ (haute disponibilité)
- **Instance type**: db.r6i.4xlarge minimum
  - vCPUs: 16
  - RAM: 128 GB
  
- **Storage**: 
  - Initial: 1 TB (SSD gp3)
  - Croissance projetée: 20%/an
  - Provisioned IOPS: 10,000 minimum
  
- **Backups**:
  - Automated backups: rétention 35 jours (conformité bancaire)
  - Snapshots manuels: conservation illimitée
  
- **Read Replicas**: 2 réplicas pour workloads reporting/analytique

#### Composants associés:
- **AWS DMS** (Database Migration Service):
  - Migration Sybase → RDS SQL Server
  - Mode CDC (Change Data Capture) pour synchronisation continue
  - Validation automatique des données
  
- **AWS Secrets Manager**:
  - Stockage credentials base de données
  - Rotation automatique des mots de passe (tous les 90 jours)
  - Intégration IAM pour accès applicatif

---

## **COUCHE 5 - DISTRIBUTION (Output)**

### Amazon S3 - Buckets de sortie par système consommateur:
- **s3://cdbac-output-midas/** (système MIDAS)
- **s3://cdbac-output-dwh/** (Data Warehouse)
- **s3://cdbac-output-smartstream/** (SmartStream)
- **s3://cdbac-output-geac/** (GEAC)
- **s3://cdbac-output-sap/** (SAP Finance)

### AWS Lambda - Connecteurs spécialisés:
- Un connecteur Lambda par système consommateur
- Conversion de formats (CSV, XML, JSON selon destination)
- Gestion des protocoles de transmission (SFTP, API, S3)

### Amazon SNS (Simple Notification Service):
- Notifications succès/échec de traitement
- Alertes violation SLA
- Intégration emails et systèmes ticketing (ServiceNow)

---

## **COUCHE 6 - OBSERVABILITÉ ET MONITORING**

### Amazon CloudWatch:

#### Logs centralisés:
- Glue Jobs execution logs
- Lambda invocations
- RDS slow query logs et error logs
- Step Functions execution history

#### Métriques custom:
- Respect SLA TIF (objectif: 23h00)
- Respect SLA AS400 (objectif: 01h00)
- Volume fichiers traités par jour
- Durée moyenne traitements ETL
- Taux d'erreur par pipeline

#### Dashboards:
- Dashboard opérationnel temps réel
- Dashboard capacité (RDS CPU, storage, IOPS)
- Dashboard business (volumétrie, SLA)

### AWS CloudTrail:
- Audit trail complet de toutes les actions API AWS
- Conformité réglementaire bancaire
- Rétention 7 ans minimum
- Intégration SIEM

### CloudWatch Alarms - Alertes critiques:
- SLA TIF non respecté (> 23h00)
- SLA AS400 non respecté (> 01h00)
- Échec traitement fichiers > 4.5 GB
- Capacité RDS > 80% (CPU, storage, memory)
- Échec backup RDS

---

## **COUCHE 7 - SÉCURITÉ**

### Amazon VPC:
- VPC dédié CDBAC (CIDR: 10.X.0.0/16)
- **Subnets privés**: RDS, Glue, Lambda (pas d'accès Internet direct)
- **Subnets publics**: AWS Transfer Family endpoints, NAT Gateways
- **Security Groups**: 
  - SG-RDS: accès Glue et Lambda uniquement
  - SG-Glue: accès S3 et RDS
  - SG-Lambda: accès sortant contrôlé
  - SG-Transfer-Family: ports SFTP (22) depuis IP sources autorisées

### AWS IAM (Identity and Access Management):
- **Rôles par service** (principe du moindre privilège):
  - Role-Glue-ETL: accès S3 read/write, RDS, Secrets Manager
  - Role-Lambda-Validator: accès S3 read, SNS publish
  - Role-Step-Functions: orchestration Glue et Lambda
  
- **Policies personnalisées** par environnement (DEV/TEST/PROD)
- **MFA obligatoire** pour accès console humain

### AWS KMS (Key Management Service):
- **Encryption at rest**:
  - S3 buckets (SSE-KMS)
  - RDS SQL Server (TDE via KMS)
  - EBS volumes (Glue, Lambda)
  
- **Encryption in transit**: TLS 1.2+ obligatoire
- **Clés managées client** (CMK) avec rotation automatique annuelle
- **Key policies** restrictives par équipe

### AWS WAF (optionnel si exposition API):
- Protection endpoints publics
- Rate limiting par IP source
- Règles anti-injection SQL

---

## **COUCHE 8 - INFRASTRUCTURE AS CODE (IaC)**

### AWS CloudFormation ou Terraform:
- **Choix recommandé**: Terraform (flexibilité multi-cloud, large communauté)
- Définition complète de l'infrastructure en code
- Gestion des 3 environnements: DEV / TEST / PROD
- Versioning Git de l'infrastructure
- State management sécurisé (S3 + DynamoDB lock)

### AWS CodePipeline + CodeBuild:
- CI/CD pour déploiement Glue jobs
- Tests automatisés (unit tests Python, integration tests)
- Validation pre-déploiement (linting, security scans)
- Rollback automatique en cas d'échec

---

## **CONTRAINTES TECHNIQUES**

### Volumétrie:
- **Fréquence**: 15 fichiers/jour (lundi-vendredi)
- **Taille fichiers**: jusqu'à 4.5+ GB (fichiers AS400)
- **Volume quotidien**: ~25 GB/jour
- **Volume annuel**: ~6.6 TB/an
- **Croissance projetée**: 20% annuelle

### Fenêtres de traitement:
- **Batch nuit**: 22h00-04h00 (SLA TIF: données disponibles à 23h00)
- **Batch matin**: 06h00-11h00 (SLA AS400: données disponibles à 01h00)

### Dimensionnement environnements:
- **Production**: ~430 GB (données actives)
- **Test**: 130-215 GB (subset production)
- **Développement**: 43-86 GB (données anonymisées)

---

## **EXIGENCES DE RENDU VISUEL**

### Format de sortie:
- **Format cible**: A4 paysage (297mm × 210mm)
- **Ratio d'aspect**: 1.41:1 (paysage)
- **Résolution**: 300 DPI minimum (garantie netteté)
- **Disposition**: HORIZONTALE (flux gauche → droite)
- **Contrainte Word**: Tous les composants visibles à 100% zoom sans scroll

### Hiérarchie typographique:
- **Titres de zones/groupes**: 18pt, BOLD
- **Noms de services AWS**: 16pt, REGULAR
- **Annotations/détails**: 14pt, REGULAR
- **Libellés de flux**: 14pt, REGULAR
- **RÈGLE ABSOLUE**: Aucun texte en dessous de 14pt

### Contraste et lisibilité:
- **Texte**: Noir pur (#000000) ou très foncé (#1a1a1a)
- **Fond**: Blanc (#FFFFFF) ou très clair
- **Contraste minimum**: 4.5:1 (WCAG AA)
- **Police**: Sans-serif (Arial, Helvetica)
- **Poids police**: REGULAR ou MEDIUM (jamais Light/Thin)
- **Anti-aliasing**: Activé

### Espacement et positionnement:
- **Padding libellés**: 6-8 pixels minimum autour de chaque texte
- **Position libellés**: Sous ou à côté des icônes (jamais superposés)
- **Éviter**: Superposition de textes, chevauchement d'icônes
- **Alignement**: Cohérent et régulier

### Taille des composants:
- **Icônes AWS**: Taille effective ≥ 900×900 pixels (à 300 DPI)
- **Boîtes/conteneurs**: Dimensionnées pour contenir icône + libellé confortablement
- **Flèches**: Épaisseur minimum 2.5pt, couleur contrastée

### Couleurs et zones fonctionnelles:
- **Zone 1 (Sources)**: Couleur neutre/grise (#E8E8E8)
- **Zone 2 (Ingestion)**: Bleu clair (#D6EAF8)
- **Zone 3 (Transformation)**: Orange clair (#FADBD8)
- **Zone 4 (Stockage)**: Vert clair (#D5F4E6)
- **Zone 5 (Distribution)**: Jaune clair (#FCF3CF)
- **Sécurité**: Rouge clair (#FADBD8) ou bordure rouge
- **Observabilité**: Violet clair (#E8DAEF)

---

## **STRUCTURE DU FLUX (GAUCHE → DROITE)**

### Zone 1 (GAUCHE): Sources On-Premise
- AS400 Mainframe
- SIS OSS
- Control-M V21-201
- Connectivité: Direct Connect / VPN

### Zone 2: Ingestion AWS
- S3 Buckets (raw-input, processed, archive)
- AWS Transfer Family
- Amazon EventBridge

### Zone 3 (CENTRE): Transformation
- AWS Glue (Data Catalog + 6 Jobs)
- AWS Lambda (validation)
- AWS Step Functions (orchestration)

### Zone 4: Stockage
- Amazon RDS for SQL Server (Multi-AZ)
- AWS DMS (migration)
- AWS Secrets Manager

### Zone 5 (DROITE): Distribution
- S3 Output Buckets (5 destinations)
- Lambda Connecteurs
- Amazon SNS (notifications)

### Zones transversales (TOP/BOTTOM):
- **Sécurité** (en haut): VPC, IAM, KMS, WAF
- **Observabilité** (en bas): CloudWatch, CloudTrail, Alarms
- **IaC** (coin inférieur droit): CloudFormation/Terraform, CodePipeline

---

## **ANNOTATIONS CRITIQUES À AFFICHER**

Sur le diagramme, inclure ces annotations en texte 14pt minimum:

- "Multi-AZ HA" (sur RDS)
- "4.5+ GB files" (près de AS400)
- "SLA: 23h00" (près de TIF input)
- "SLA: 01h00" (près de AS400 input)
- "150 Shell → Python" (près de Glue Jobs)
- "300 DPI output" (métadonnée technique)
- "6.6 TB/year" (volumétrie globale)
- "20%/year growth" (projection)

---

## **CONFORMITÉ**

Architecture conforme au **AWS Well-Architected Framework**:
- **Operational Excellence**: IaC, CI/CD, monitoring
- **Security**: Encryption, IAM, VPC, least privilege
- **Reliability**: Multi-AZ, backups, retry logic
- **Performance Efficiency**: Glue autoscaling, RDS sizing
- **Cost Optimization**: S3 lifecycle, Intelligent Tiering
- **Sustainability**: Services managés, autoscaling

---

## **CHECKLIST DE VALIDATION FINALE**

Avant livraison du diagramme, vérifier:
- [ ] Tous les textes sont ≥ 14pt
- [ ] Contraste texte/fond ≥ 4.5:1
- [ ] Flèches épaisses (2.5pt) et directionnelles
- [ ] Icônes AWS ≥ 900×900 pixels effectifs
- [ ] Aucune superposition de texte
- [ ] Flux logique gauche → droite respecté
- [ ] Zones fonctionnelles colorées et étiquetées
- [ ] Annotations critiques présentes (SLA, volumétrie)
- [ ] RDS SQL Server (pas Aurora) visible
- [ ] Multi-AZ clairement indiqué
- [ ] Export PNG à 300 DPI
- [ ] Lisibilité à 100% zoom dans Word A4 paysage

---
