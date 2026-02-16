# AWS Architecture Diagram - Generic Template

**Objectif**: [DÉCRIVEZ ICI VOTRE OBJECTIF - Ex: Créer un diagramme d'architecture AWS pour...]

---

## INSTRUCTIONS CRITIQUES POUR GRAPHVIZ - CONFIGURATION STANDARD

Le serveur MCP doit utiliser les attributs Graphviz suivants dans le code Python du diagramme :

```python
graph_attr = {
    "fontsize": "45",
    "dpi": "300",
    "nodesep": "1.0", 
    "ranksep": "1.0",
    "pad": "2.5"
}

node_attr = {
    "fontsize": "14",
    "width": "1.4",
    "height": "1.9"
}

edge_attr = {
    "fontsize": "16"
}

with Diagram("[TITRE DU DIAGRAMME]", 
             show=False, 
             direction="LR",
             graph_attr=graph_attr,
             node_attr=node_attr,
             edge_attr=edge_attr):
    # Diagramme ici
```

### Paramètres OBLIGATOIRES:
- `graph_attr["fontsize"]`: "40-50" (taille police titre et étiquettes générales)
- `node_attr["fontsize"]`: "18-22" (taille police libellés des nœuds/services AWS)
- `edge_attr["fontsize"]`: "14-18" (taille police libellés des connexions)
- `graph_attr["dpi"]`: "300" (résolution haute définition)
- `direction`: "LR" (Left to Right - gauche à droite pour format paysage)
- `node_attr["width"]`: "2.5-3.0" (largeur icônes)
- `node_attr["height"]`: "1.9" (hauteur icônes - valeur par défaut)

### RÈGLE CRITIQUE - TAILLE POLICE DES CLUSTERS:
- Les titres des Clusters (frames) doivent utiliser `fontsize="15"` en GRAS
- Utiliser `style="bold"` dans les attributs de chaque Cluster
- Exemple: `with Cluster("AWS Ingestion", graph_attr={"fontsize": "15", "style": "bold"}):`

### RÈGLE CRITIQUE - LABELS SUR UNE SEULE LIGNE:
- Tous les labels de nœuds doivent être sur UNE SEULE LIGNE (pas de \n)
- Utiliser UNIQUEMENT le nom du service, sans détails techniques
- Exemples: "Lambda" au lieu de "Lambda validation (10 GB)", "Control-M" au lieu de "Control-M V21-201", "S3" au lieu de "S3 Raw Input"
- Les détails techniques (versions, capacités, configurations) doivent être documentés ailleurs, pas dans les labels

---

## ARCHITECTURE À CRÉER

[DÉCRIVEZ ICI VOTRE ARCHITECTURE - Remplacez les sections suivantes par votre contenu spécifique]

### COUCHE 1 - [NOM DE LA COUCHE]

[Décrivez les composants de cette couche]

Exemples:
- Service AWS 1: [description et détails]
- Service AWS 2: [description et détails]
- Connectivité: [détails de connexion]

### COUCHE 2 - [NOM DE LA COUCHE]

[Décrivez les composants de cette couche]

### COUCHE 3 - [NOM DE LA COUCHE]

[Décrivez les composants de cette couche]

[Ajoutez autant de couches que nécessaire...]

---

## CONTRAINTES TECHNIQUES (Optionnel)

[Ajoutez vos contraintes spécifiques si applicable]

Exemples:
- Volumétrie: [détails]
- Fenêtres de traitement: [détails]
- Environnements: [détails]
- Performance: [détails]

---

## EXIGENCES DE DIMENSIONNEMENT IMAGE PNG

Contraintes pour format A4 paysage à 100% zoom dans Word:
- Ratio d'aspect: 297:210 (1.41:1 - format paysage)
- Résolution: 300 DPI minimum
- Disposition: HORIZONTALE (gauche → droite)
- Tous les composants visibles sans scroll

---

## EXIGENCES VISUELLES

Structure du flux (GAUCHE → DROITE):
- Zone 1 (GAUCHE): [Décrivez la zone source]
- Zone 2: [Décrivez la zone d'ingestion]
- Zone 3 (CENTRE): [Décrivez la zone de traitement]
- Zone 4: [Décrivez la zone de stockage]
- Zone 5 (DROITE): [Décrivez la zone de sortie]
- Zones transversales: [Sécurité, Observabilité, etc.]

Éléments visuels:
- Couleurs distinctes par zone fonctionnelle (utiliser Cluster de diagrams)
- Flèches directionnelles pour flux de données
- Icônes AWS standards
- Annotations pour éléments critiques (si nécessaire)

---

## CONFORMITÉ

AWS Well-Architected Framework

---

## INSTRUCTIONS D'UTILISATION DE CE TEMPLATE

1. Remplacez `[DÉCRIVEZ ICI VOTRE OBJECTIF]` par votre objectif spécifique
2. Remplacez `[TITRE DU DIAGRAMME]` par le titre de votre diagramme
3. Remplacez les sections `[NOM DE LA COUCHE]` par vos couches d'architecture
4. Décrivez chaque composant AWS et ses interactions
5. Ajoutez vos contraintes techniques spécifiques
6. Adaptez la structure du flux selon votre architecture
7. Conservez TOUTES les règles de formatage (tailles de police, labels, etc.)
