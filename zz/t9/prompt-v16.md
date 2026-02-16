**Objectif**: Créer un diagramme d'architecture AWS pour la modernisation du système CDBAC de la Banque Nationale du Canada.

**INSTRUCTIONS CRITIQUES POUR GRAPHVIZ - TAILLE DES LIBELLÉS**

Le serveur MCP doit utiliser les attributs Graphviz suivants dans le code Python du diagramme :

```python
graph_attr = {
    "fontsize": "45",
    "dpi": "300"
}

node_attr = {
    "fontsize": "20",
    "width": "2.5",
    "height": "2.5"
}

edge_attr = {
    "fontsize": "16"
}

with Diagram("CDBAC Modernization", 
             show=False, 
             direction="LR",
             graph_attr=graph_attr,
             node_attr=node_attr,
             edge_attr=edge_attr):
    # Diagramme ici
```

**Paramètres OBLIGATOIRES:**
- `graph_attr["fontsize"]`: "40-50" (taille police titre et étiquettes générales)
- `node_attr["fontsize"]`: "18-22" (taille police libellés des nœuds/services AWS)
- `edge_attr["fontsize"]`: "14-18" (taille police libellés des connexions)
- `graph_attr["dpi"]`: "300" (résolution haute définition)
- `direction`: "LR" (Left to Right - gauche à droite pour format paysage)
- `node_attr["width"]`: "2.5-3.0" (largeur icônes)
- `node_attr["height"]`: "2.5-3.0" (hauteur icônes)

**COUCHE 1 - SOURCES DE DONNÉES (On-Premise/Externe)**

Composants externes:
- AS400 (Mainframe) transmettant via MFT: fichiers Sidecar, Position Murex, Réconciliation DAS (volumétrie: 4.5+ GB par fichier)
- SIS OSS (Système source) envoyant fichiers TIF directement (SLA: 23h00)
- Control-M V21-201 (déjà sur AWS) orchestrant les traitements quotidiens (22h-03h et 06h-09h)

Connectivité: AWS Direct Connect ou VPN Site-to-Site entre on-premise et AWS

**COUCHE 2 - INGESTION (Landing Zone AWS)**

Amazon S3 avec buckets structurés:
- s3://cdbac-raw-input/ (zone d'atterrissage brute avec sous-dossiers /tif-files/ et /as400-files/, lifecycle vers S3 Intelligent-Tiering après 30 jours)
- s3://cdbac-processed/ (fichiers transformés)
- s3://cdbac-archive/ (archivage S3 Glacier)

AWS Transfer Family: endpoint SFTP pour réception AS400, intégration S3

Amazon EventBridge: déclenchement sur S3 PutObject, orchestration pipeline, intégration Control-M

**COUCHE 3 - TRANSFORMATION (ETL)**

AWS Glue:
- Glue Data Catalog (schémas TIF, métadonnées AS400)
- Glue Jobs PySpark/Python (6 jobs principaux: TIF-Loader, AS400-Sidecar-Processing, Murex-Position-Processing, DAS-Reconciliation, GL-Transactions-Generation, Balance-Calculations)
- Migration de 150 scripts Shell vers Python

AWS Lambda: validation fichiers, calculs légers, notifications (configuration: 10GB RAM, timeout 15 min)

AWS Step Functions: orchestration workflows complexes, gestion dépendances, retry logic

**COUCHE 4 - STOCKAGE DE DONNÉES**

Amazon RDS for SQL Server (option principale):
- Configuration Multi-AZ haute disponibilité
- Instance: db.r6i.4xlarge minimum
- Storage: 1TB initial (croissance 20%/an)
- Backups automatiques: rétention 7-35 jours
- Read Replicas pour reporting

OU Amazon Aurora PostgreSQL (alternative):
- Cluster avec autoscaling
- Aurora Serverless v2

AWS DMS: migration Sybase → RDS SQL Server avec CDC

AWS Secrets Manager: gestion credentials avec rotation automatique

**COUCHE 5 - DISTRIBUTION (Output)**

Amazon S3 - Buckets de sortie:
- s3://cdbac-output-midas/
- s3://cdbac-output-dwh/
- s3://cdbac-output-smartstream/
- s3://cdbac-output-geac/
- s3://cdbac-output-sap/

AWS Lambda: connecteurs par système consommateur avec conversion format

Amazon SNS: notifications succès/échec, alertes SLA

**COUCHE 6 - OBSERVABILITÉ**

Amazon CloudWatch:
- Logs centralisés (Glue, Lambda, RDS)
- Métriques custom SLA
- Dashboards: volume fichiers, durée traitements, erreurs, capacité RDS

AWS CloudTrail: audit trail complet, conformité bancaire

CloudWatch Alarms: SLA TIF (23h00), SLA AS400 (01h00), échecs fichiers 4.5GB+, capacité RDS >80%

**COUCHE 7 - SÉCURITÉ**

Amazon VPC: VPC dédié, subnets privés (RDS/Glue), subnets publics (endpoints), Security Groups par couche

AWS IAM: rôles par service, principe moindre privilège

AWS KMS: encryption at rest (S3, RDS, EBS) et in transit (TLS/SSL), clés managées client

AWS WAF (si API Gateway): protection endpoints, rate limiting

**COUCHE 8 - INFRASTRUCTURE AS CODE**

AWS CloudFormation ou Terraform: définition infrastructure complète, environnements DEV/TEST/PROD

AWS CodePipeline + CodeBuild: CI/CD Glue jobs, tests automatisés

**CONTRAINTES TECHNIQUES**

Volumétrie:
- 15 fichiers/jour (lundi-vendredi)
- Fichiers jusqu'à 4.5+ GB
- 25 GB/jour, 6.6 TB/an
- Croissance: 20% annuelle

Fenêtres traitement:
- 22h00-04h00 (SLA TIF 23h00)
- 06h00-11h00 (SLA AS400 01h00)

Environnements:
- Production: ~430 GB
- Test: 130-215 GB
- Développement: 43-86 GB

**EXIGENCES DE DIMENSIONNEMENT IMAGE PNG**

Contraintes pour format A4 paysage à 100% zoom dans Word:
- Ratio d'aspect: 297:210 (1.41:1 - format paysage)
- Résolution: 300 DPI minimum
- Disposition: HORIZONTALE (gauche → droite)
- Tous les composants visibles sans scroll

**EXIGENCES CRITIQUES POUR LA LISIBILITÉ DES LIBELLÉS**

PRIORITÉ ABSOLUE - Taille des polices:
- Taille de police des libellés: MINIMUM 12pt (idéalement 14-16pt)
- Les noms des services AWS doivent être parfaitement lisibles à 100% de zoom dans Word A4 paysage
- Utiliser des polices SANS-SERIF claires (Arial, Helvetica, ou équivalent)
- Poids de police: REGULAR ou MEDIUM (pas Light ou Thin)
- JAMAIS de texte en dessous de 11pt

Contraste et visibilité du texte:
- Contraste élevé: texte NOIR (#000000) ou très foncé (#1a1a1a) sur fond BLANC ou très clair
- Éviter absolument les textes gris clair ou à faible contraste
- Si fond coloré: s'assurer que le texte reste parfaitement lisible (contraste minimum 4.5:1)

Espacement et positionnement des libellés:
- Espace suffisant autour de chaque libellé (padding minimum 4-6 pixels)
- Libellés positionnés clairement sous ou à côté des icônes (jamais superposés)
- Éviter la superposition de textes
- Alignement cohérent des libellés

Qualité de rendu du texte:
- Anti-aliasing activé pour un rendu net des caractères
- Résolution suffisante pour que le texte reste sharp (pas pixelisé)
- DPI élevé: 300 DPI minimum pour garantir la netteté

Taille des icônes et composants:
- Icônes AWS: taille suffisante (minimum 48×48 pixels, idéalement 64×64 pixels ou plus)
- Boîtes/conteneurs: assez grands pour contenir icône + libellé lisible
- Rapport harmonieux entre taille icône et taille texte

Hiérarchie visuelle des textes:
- Titres de zones/groupes: 16-18pt, BOLD
- Noms de services AWS: 14-16pt, MEDIUM ou REGULAR
- Annotations/détails: 12-14pt, REGULAR
- Jamais en dessous de 12pt pour quelque texte que ce soit

**EXIGENCES VISUELLES**

Éléments visuels:
- Couleurs distinctes par zone fonctionnelle
- Flèches directionnelles ÉPAISSES (minimum 2-3px) pour flux de données
- Icônes AWS standards (taille optimisée: 64×64px minimum)
- Mise en évidence Multi-AZ
- Points de monitoring CloudWatch identifiés
- Annotations capacités critiques (4.5GB, SLA) avec texte 14pt minimum

Structure du flux (GAUCHE → DROITE):
- Zone 1 (GAUCHE): Sources on-premise (AS400, SIS OSS, Control-M)
- Zone 2: Ingestion AWS (S3, Transfer Family, EventBridge)
- Zone 3 (CENTRE): Transformation (Glue, Lambda, Step Functions)
- Zone 4: Stockage (RDS/Aurora, DMS, Secrets Manager)
- Zone 5 (DROITE): Distribution (S3 outputs, Lambda, SNS)
- Zones transversales (en haut ou en bas): Sécurité (VPC, IAM, KMS), Observabilité (CloudWatch, CloudTrail), IaC

Principe de conception:
- TEXTES LISIBLES = PRIORITÉ #1
- Icônes grandes et reconnaissables
- Lignes épaisses et visibles
- Contraste maximal
- Résolution élevée (300 DPI)
Éléments visuels:
- Couleurs distinctes par zone fonctionnelle (utiliser Cluster de diagrams)
- Flèches directionnelles pour flux de données
- Icônes AWS standards
- Annotations capacités critiques (4.5GB, SLA)

**CONFORMITÉ**: AWS Well-Architected Framework

---
