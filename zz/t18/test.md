# AWS Architecture Diagram - Template V2 (Single Placeholder)



## PARAMÈTRES OBLIGATOIRES (NE PAS MODIFIER)

**Configuration Graphviz:**
- `graph_attr["fontsize"]`: "30-35" (taille police titre et étiquettes générales)
- `node_attr["fontsize"]`: "15-18" (taille police libellés des nœuds/services AWS)
- `edge_attr["fontsize"]`: "14-18" (taille police libellés des connexions)
- `graph_attr["dpi"]`: "96" (résolution optimisée pour affichage Word)
- `direction`: "LR" (Left to Right - gauche à droite pour format paysage)
- `node_attr["width"]`: "1.1" (largeur icônes optimisée)
- `node_attr["height"]`: "0.6" (hauteur icônes optimisée)
- `graph_attr["nodesep"]`: "0.6" (espacement vertical entre nœuds)
- `graph_attr["ranksep"]`: "0.8" (espacement horizontal entre couches)
- `graph_attr["pad"]`: "0.5" (marges du diagramme)

**RÈGLE CRITIQUE - TAILLE POLICE DES CLUSTERS:**
- Les titres des Clusters (frames) doivent utiliser `fontsize="15"` en GRAS
- Utiliser `style="bold"` dans les attributs de chaque Cluster
- Ajouter `margin="30"` pour éviter le chevauchement des icônes avec le cadre du Cluster
- Exemple: `with Cluster("AWS Ingestion", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):`

**RÈGLE CRITIQUE - LABELS SUR UNE SEULE LIGNE:**
- Tous les labels de nœuds doivent être sur UNE SEULE LIGNE (pas de \n)
- Utiliser UNIQUEMENT le nom du service, sans détails techniques
- Exemples: "Lambda" au lieu de "Lambda validation (10 GB)", "Control-M" au lieu de "Control-M V21-201", "S3" au lieu de "S3 Raw Input"
- Les détails techniques (versions, capacités, configurations) doivent être documentés ailleurs, pas dans les labels

**EXIGENCES DE DIMENSIONNEMENT IMAGE PNG:**
- Ratio d'aspect: 297:210 (1.41:1 - format paysage)
- Résolution: 96 DPI minimum
- Disposition: HORIZONTALE (gauche → droite)
- Tous les composants visibles sans scroll dans Word à 100%

**EXIGENCES VISUELLES:**
- Structure du flux: GAUCHE → DROITE
- Couleurs distinctes par zone fonctionnelle (utiliser Cluster de diagrams)
- Flèches directionnelles pour flux de données
- Icônes AWS standards
- Conformité: AWS Well-Architected Framework

---

## DESCRIPTION DE L'ARCHITECTURE (MODIFIEZ UNIQUEMENT CETTE SECTION)

Je vais créer un prompt complet pour demander une architecture AWS de reconnaissance d'images automatisée.

---

**Prompt pour Architecture AWS de Reconnaissance d'Images Automatisée:**

J'ai besoin d'aide pour concevoir une architecture AWS complète pour un système de reconnaissance d'images automatisé. Veuillez créer un diagramme d'architecture détaillé et une documentation incluant :

**Exigences de l'Application :**
- Type de reconnaissance (détection d'objets, classification, reconnaissance faciale, OCR, analyse de scènes)
- Volume de traitement (ex: 10,000 images/jour, traitement en temps réel ou batch)
- Sources des images (upload utilisateur, IoT, caméras de surveillance, flux vidéo)
- Précision et performance requises
- Formats d'images supportés (JPEG, PNG, TIFF, vidéo)

**Composants Clés à Inclure :**

1. **Ingestion des Images :**
   - Points d'entrée (S3 upload, API Gateway, IoT Core, Kinesis Video Streams)
   - Validation et preprocessing des images
   - Gestion des différents formats et tailles

2. **Stockage :**
   - S3 pour images brutes et traitées
   - Organisation par buckets (raw, processed, archive)
   - Lifecycle policies pour optimisation des coûts
   - Versioning et protection des données

3. **Services de Reconnaissance d'Images :**
   - Amazon Rekognition (détection objets, visages, texte, modération contenu)
   - Amazon Textract (extraction de texte et données de documents)
   - SageMaker avec modèles personnalisés (YOLO, ResNet, custom CNN)
   - Bedrock pour vision multimodale
   - Choix entre services managés vs modèles custom

4. **Pipeline de Traitement :**
   - Déclenchement automatique (S3 Events, EventBridge)
   - Orchestration des workflows (Step Functions)
   - Traitement parallèle (Lambda, Batch, ECS)
   - Gestion des files d'attente (SQS) pour traitement asynchrone

5. **Post-Traitement et Enrichissement :**
   - Filtrage et validation des résultats
   - Scoring de confiance et seuils
   - Enrichissement avec métadonnées
   - Intégration avec bases de données vectorielles (OpenSearch)

6. **Stockage des Résultats :**
   - DynamoDB pour métadonnées et résultats structurés
   - RDS/Aurora pour données relationnelles
   - ElastiCache pour mise en cache des résultats fréquents
   - S3 pour images annotées et rapports

7. **API et Interface :**
   - API REST (API Gateway + Lambda)
   - WebSocket pour notifications en temps réel
   - SDK pour intégration client
   - Interface web pour visualisation (S3 + CloudFront)

8. **Analyse et Recherche :**
   - Indexation des résultats (OpenSearch, Elasticsearch)
   - Recherche par similarité visuelle
   - Analytics et tableaux de bord (QuickSight)

9. **Sécurité et Conformité :**
   - Chiffrement des images (KMS)
   - IAM roles et policies granulaires
   - VPC et isolation réseau
   - Audit trail (CloudTrail)
   - Conformité RGPD pour données biométriques
   - Anonymisation/floutage automatique si nécessaire

10. **Monitoring et Alertes :**
   - CloudWatch pour métriques et logs
   - Alarmes sur taux d'erreur, latence, coûts
   - Monitoring de la qualité des prédictions
   - Dashboards de performance

11. **Optimisation :**
   - Auto-scaling selon la charge
   - Compression et redimensionnement d'images
   - Utilisation de Spot Instances pour batch processing
   - CDN (CloudFront) pour distribution
   - Cost optimization avec S3 Intelligent-Tiering

**Cas d'Usage Spécifiques (choisir selon besoin) :**
- **Modération de contenu :** Filtrage automatique d'images inappropriées
- **Surveillance sécurité :** Détection d'intrusion, reconnaissance de plaques
- **Retail :** Reconnaissance de produits, analyse d'inventaire
- **Médical :** Analyse d'imagerie médicale (avec conformité HIPAA)
- **Manufacturing :** Contrôle qualité visuel automatisé
- **Documents :** OCR et extraction de données de factures/formulaires

**Options Avancées :**
- Traitement vidéo frame par frame
- Détection d'anomalies et alertes en temps réel
- Re-training automatique des modèles (MLOps)
- A/B testing de différents modèles
- Multi-région pour haute disponibilité
- Edge computing (AWS Panorama, IoT Greengrass)

**Livrables Attendus :**
1. Diagramme d'architecture visuel détaillé
2. Description de chaque composant et justification des choix
3. Flux de données étape par étape
4. Estimation des coûts AWS
5. Recommandations de bonnes pratiques
6. Stratégie de scalabilité et performance
7. Plan de déploiement et migration



Incluez:
- Objectif du diagramme
- Liste des services AWS par couche/zone
- Flux de données entre les services
- Contraintes techniques (volumétrie, SLA, etc.)
- Toute information pertinente pour générer le diagramme

Exemple de format:

**Objectif**: Créer un diagramme pour [votre cas d'usage]

**Couche 1 - Sources**:
- Service1: description
- Service2: description

**Couche 2 - Ingestion**:
- S3: buckets pour données brutes
- EventBridge: déclenchement des pipelines

**Couche 3 - Traitement**:
- Lambda: traitement léger
- Glue: ETL

[etc...]

---
