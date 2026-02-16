
**Contexte du projet :**
Architecture cible AWS pour le système CDBAC (système de paramétrisation du Grand Livre) de la Banque Nationale du Canada. Infrastructure migrée depuis Unix AIX avec base de données Sybase ASE. Stratégie Lift & Shift : Conservation de l'architecture existante sur infrastructure EC2.

**Architecture à générer :**

**1. Composants On-Premise (Sources)**

**Systèmes sources :**
- Control-M Scheduler (V0225) : Orchestration et déclenchement des traitements quotidiens
- SIS OSS : Source de fichiers TIF (Transaction Interface Files) des marchés financiers, envoi direct quotidien
- AS400 : Source de fichiers (sidecar, positions Murex, réconciliation DAS)
- MFT (Managed File Transfer) Platform : Plateforme de transfert sécurisé, point central de réception des fichiers AS400

**Systèmes consommateurs :**
- SmartStream (SMS GL) : Grand Livre FBN
- GEAC (LOB GL) : Grand Livre BNC
- MIDAS : Système de reporting
- DWH (Data Warehouse) : Entrepôt de données

**2. Infrastructure AWS**

**Connectivité :**
- AWS Direct Connect ou VPN Site-to-Site : Connexion réseau BNC on-premise vers AWS
- VPC principal avec sous-réseaux privés (Private Subnets) dans 2 Availability Zones minimum pour haute disponibilité
- Security Groups : Contrôle d'accès par instance
- Network ACLs : Sécurité réseau au niveau des sous-réseaux

**Couche Compute :**

Instance EC2 - Serveur d'application CDBAC (dans sous-réseau privé) :
- Type : Linux (migré depuis AIX Unix)
- Fonctions :
  - Hébergement des scripts SQR/SQT
  - Hébergement des scripts KornShell/Bash
  - Point de réception des fichiers TIF et autres fichiers sources
  - Exécution du TIF Loader
  - Traitement de 15 fichiers quotidiens (certains jusqu'à 4.5 GB)

Instance EC2 - Base de données Sybase ASE (dans sous-réseau privé) :
- Type d'instance : Memory-optimized (r5 ou r6i)
- Hébergement de Sybase ASE Database
- Volumes EBS attachés

**Couche Stockage :**

Volumes EBS (Elastic Block Storage) attachés aux instances EC2 :
- Type gp3 : Performance générale
- Type io2 : Hautes performances pour gros fichiers (si nécessaire)
- Capacités :
  - Base de données : 60-80 GB
  - Fichiers transactionnels : ~25 GB/jour, projection ~24 TB sur 3 ans

Amazon EFS (Elastic File System) - Optionnel :
- Système de fichiers partagé si nécessaire

**Services Managés AWS :**

AWS Systems Manager :
- Gestion des patches
- Maintenance OS

Amazon CloudWatch :
- Monitoring des performances EC2
- Alertes et notifications
- Logs centralisés

AWS Backup ou EBS Snapshots :
- Sauvegardes automatisées
- Protection des données

**3. Flux de Données**

**Flux Entrants (Sources externes on-premise → AWS) :**
- Control-M (0225) → EC2 CDBAC : Déclenchement des traitements quotidiens via job scheduling
- SIS OSS → EC2 CDBAC : Envoi direct de fichiers TIF quotidiens
- AS400 → MFT Platform → EC2 CDBAC : Fichiers sidecar, positions Murex, réconciliation DAS via transfert sécurisé
- MFT Platform → EC2 CDBAC : Point central de réception sécurisée des fichiers

**Flux Internes AWS :**
- EC2 Application Server ↔ EC2 Sybase Database : Flux bidirectionnel pour TIF Loader, scripts SQR/SQT, traitement de données
- EC2 instances → CloudWatch : Envoi de métriques, logs, données de monitoring
- EBS Volumes → AWS Backup / EBS Snapshots : Sauvegardes automatisées

**Flux Sortants (AWS → Systèmes consommateurs on-premise) :**
- EC2 CDBAC → SmartStream (SMS GL) : Écritures Grand Livre FBN
- EC2 CDBAC → GEAC (LOB GL) : Écritures Grand Livre BNC
- EC2 CDBAC → MIDAS : Rapports et données de reporting
- EC2 CDBAC → DWH : Données pour entrepôt de données
- Transit via Direct Connect/VPN

**4. Zones de Sécurité**

**Zone On-Premise :**
- Control-M
- MFT Platform
- SIS OSS
- AS400
- Systèmes consommateurs (SmartStream, GEAC, MIDAS, DWH)

**Zone AWS VPC :**
- Sous-réseaux privés (Private Subnets)
- Instances EC2 (Application et Database)
- Security Groups pour contrôle d'accès granulaire
- Network ACLs pour sécurité au niveau réseau

**5. Caractéristiques Opérationnelles**

**Volume de traitement :**
- Fréquence : Quotidienne, lundi-vendredi
- 15 fichiers par jour
- Taille maximale : 4.5 GB par fichier

**Volumétrie base de données :**
- CDBAC actuel : ~60 GB
- Croissance projetée : 20% par an

**Approche architecture :**
- Stratégie : Lift & Shift (Rehost)
- Conservation de l'architecture existante
- Réplication de l'environnement AIX Unix vers Linux sur EC2
- Sybase ASE maintenu tel quel sur EC2

**Titre du diagramme :** Architecture AWS Cible - Option 1 : Lift & Shift CDBAC

**Sous-titre :** Banque Nationale du Canada - Infrastructure EC2