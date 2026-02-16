
**Prompt pour création d'architecture système - Infrastructure Actuelle CDBAC National Bank of Canada**

**Titre du système :** "CDBAC System - National Bank of Canada - Current Infrastructure"

**Infrastructure physique :** Serveur AIX v7.2 (7200-05-10-2520)

**Section Sources de données (côté gauche)**
* Titre de section : "Data Sources - Daily Batch, Mainframe"
* Source 1 : "SIS/OSS (Opérations)" qui envoie des fichiers TIF
* Source 2 : "AS400" contenant 3 sous-modules :
   * "Murex"
   * "Sidecar"
   * "Reconciliation"

**Composant de transfert central**
* "4007-MFT" (Managed File Transfer)
* Reçoit :
   * Fichiers TIF depuis SIS/OSS (label : "TIF Files")
   * Connexions depuis AS400
   * Fichiers différents (label : "different files")

**Orchestrateur**
* "0225-Control-M"
* Version : "V21-201"

**Zone Serveur AIX**
Header : "0252 - CDB4C serveur AIX v7.2 (7200-05-10-2520)"

**Pipeline de traitement (à l'intérieur du serveur AIX) :**

1. "Local Storage"
   * Composant au-dessus : "0252-CDB4C TIF loader"
   * Reçoit les fichiers depuis 4007-MFT
   * Connexion "charge" vers le pipeline

2. Label : "150 scripts"

3. "KornShell KSH88"

4. "Compiled SQL/SCI"

5. "Sybase 16.0 SP2"
   * "Stored Procedure" (connexion bidirectionnelle avec Sybase)

6. "Output"

**Section Operations (monitoring externe)**
* "CloudWatch"
* "Dynatrace"

**Section Target Systems**
* "SAP GL"
* "Smart Stream"
* "BenefitStream"
* "Reporting"

**Composant de transformation**
* "MFT" (deuxième instance)

**Systèmes finaux**
* "Data Warehouse"
* "Midas"

**Flux de données :**
* SIS/OSS → 4007-MFT (label: "TIF Files")
* AS400 (Murex, Sidecar, Reconciliation) → 4007-MFT
* 0225-Control-M orchestre le flux
* 4007-MFT → Local Storage (serveur AIX)
* Local Storage → KSH88 → Compiled SQL/SCI → Sybase 16.0 SP2
* Sybase ↔ Stored Procedure (bidirectionnel)
* CloudWatch et Dynatrace monitore le serveur AIX
* Output → MFT (deuxième instance) → SAP GL
* SAP GL → Smart Stream → BenefitStream → Reporting → Data Warehouse → Midas