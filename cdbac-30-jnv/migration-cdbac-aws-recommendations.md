# Plan de Migration CDBAC vers AWS - Recommandations Professionnelles

## Résumé Exécutif

Basé sur la documentation AWS officielle et les retours d'expérience de migrations similaires, voici les recommandations pour migrer votre système CDBAC d'AIX/Sybase vers AWS.

**Point Critique**: AWS RDS ne permet PAS l'exécution de scripts shell (KSH) directement depuis la base de données. RDS est un service managé qui restreint l'accès shell et les procédures système avancées comme `xp_cmdshell`.

---

## 1. Architecture Cible Recommandée

### 1.1 Base de Données
**Option A: RDS SQL Server (Recommandé pour migration rapide)**
- Amazon RDS for SQL Server (Enterprise/Standard Edition)
- Multi-AZ pour haute disponibilité
- Automated backups et point-in-time recovery
- **Limitation**: Pas d'accès shell, pas de `xp_cmdshell`

**Option B: EC2 avec SQL Server (Si besoin de contrôle total)**
- SQL Server sur EC2 si vous avez absolument besoin d'exécuter des commandes système
- Plus de maintenance opérationnelle
- Coûts de licence à considérer

**Migration Sybase → SQL Server**
- Utiliser AWS Schema Conversion Tool (SCT)
- Utiliser AWS Database Migration Service (DMS)
- Sybase et SQL Server partagent le même dialecte T-SQL (facilite la migration)

### 1.2 Orchestration des Scripts KSH

**Solution Recommandée: Refactorisation vers Services AWS Natifs**

```
Control-M (On-Prem) → Amazon EventBridge Scheduler + AWS Step Functions
Scripts KSH → AWS Lambda + AWS Batch + Step Functions
```

#### Architecture Proposée:

```
┌─────────────────────────────────────────────────────────────┐
│ INGESTION                                                    │
├─────────────────────────────────────────────────────────────┤
│ SIS/OSS → S3 (Input Bucket)                                │
│ AS400 (Murex/Sidecar/Recon) → AWS Transfer Family → S3     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ ORCHESTRATION                                                │
├─────────────────────────────────────────────────────────────┤
│ EventBridge Scheduler (remplace Control-M)                  │
│   ↓                                                          │
│ AWS Step Functions (workflow orchestration)                 │
│   ↓                                                          │
│ ┌──────────────┬──────────────┬──────────────┐            │
│ │ Lambda       │ AWS Batch    │ ECS/Fargate  │            │
│ │ (scripts     │ (jobs        │ (containers) │            │
│ │ légers)      │ lourds)      │              │            │
│ └──────────────┴──────────────┴──────────────┘            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ TRAITEMENT                                                   │
├─────────────────────────────────────────────────────────────┤
│ RDS SQL Server (Multi-AZ)                                   │
│   - Procédures stockées (logique métier)                   │
│   - Pas d'exécution de scripts shell                       │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ SORTIE                                                       │
├─────────────────────────────────────────────────────────────┤
│ S3 (Output Bucket) → AWS Transfer Family                    │
│   ↓                                                          │
│ SAP GL / Smart Stream / Data Warehouse / Midas             │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Stratégie de Migration des Scripts KSH

### 2.1 Analyse et Catégorisation

**Catégorie 1: Scripts de Transformation de Données**
- **Migration vers**: AWS Lambda (Python/Node.js) ou AWS Glue
- **Raison**: Logique métier simple, traitement de fichiers

**Catégorie 2: Scripts d'Orchestration**
- **Migration vers**: AWS Step Functions
- **Raison**: Gestion de workflows, dépendances entre tâches

**Catégorie 3: Scripts de Chargement de Données**
- **Migration vers**: AWS Batch ou AWS Glue
- **Raison**: Jobs longs, traitement batch intensif

**Catégorie 4: Scripts SQL (SQR/SQT)**
- **Migration vers**: Procédures stockées RDS + Lambda pour orchestration
- **Raison**: Logique SQL reste dans la base de données

### 2.2 Matrice de Décision

| Type de Script | Service AWS | Justification |
|----------------|-------------|---------------|
| Lecture fichier TIF + chargement DB | Lambda + S3 | Événementiel, léger |
| Transformation données complexe | AWS Batch | CPU/mémoire intensif |
| Orchestration multi-étapes | Step Functions | Workflow visuel, gestion erreurs |
| Exécution SQL compilé (SQR/SQT) | Lambda → RDS | Invocation procédures stockées |
| Transfert fichiers | AWS Transfer Family | Remplacement MFT |

---

## 3. Exemple de Refactorisation

### Script KSH Original (Simplifié)
```bash
#!/bin/ksh
# Lecture fichier, transformation, chargement DB

INPUT_FILE="/input/data.txt"
sqlplus user/pass@db <<EOF
  EXEC load_data('$INPUT_FILE');
EOF
```

### Solution AWS Équivalente

#### Option A: Lambda + RDS
```python
# Lambda Function
import boto3
import pymssql

def lambda_handler(event, context):
    # Récupérer fichier depuis S3
    s3 = boto3.client('s3')
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    obj = s3.get_object(Bucket=bucket, Key=key)
    data = obj['Body'].read().decode('utf-8')
    
    # Connexion RDS et exécution procédure stockée
    conn = pymssql.connect(
        server=os.environ['DB_HOST'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASS'],
        database=os.environ['DB_NAME']
    )
    cursor = conn.cursor()
    cursor.callproc('load_data', (data,))
    conn.commit()
    
    return {'statusCode': 200}
```

#### Option B: AWS Batch (pour jobs lourds)
```python
# Batch Job (Container)
import boto3
import pymssql
import sys

def process_large_file():
    s3 = boto3.client('s3')
    bucket = sys.argv[1]
    key = sys.argv[2]
    
    # Traitement intensif
    # ...
    
    # Chargement en base
    conn = pymssql.connect(...)
    # ...
```

#### Step Functions (Orchestration)
```json
{
  "Comment": "Workflow CDBAC",
  "StartAt": "CheckFileArrival",
  "States": {
    "CheckFileArrival": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:check-file",
      "Next": "ProcessFile"
    },
    "ProcessFile": {
      "Type": "Task",
      "Resource": "arn:aws:states:::batch:submitJob.sync",
      "Parameters": {
        "JobDefinition": "process-cdbac-data",
        "JobName": "cdbac-job"
      },
      "Next": "LoadToDatabase"
    },
    "LoadToDatabase": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:load-db",
      "End": true
    }
  }
}
```

---

## 4. Remplacement de Control-M

### Solution AWS Native

**Amazon EventBridge Scheduler**
- Planification cron-like
- Déclenchement de Step Functions, Lambda, Batch
- Gestion des dépendances via Step Functions

**Exemple de Configuration**
```json
{
  "Name": "daily-cdbac-job",
  "ScheduleExpression": "cron(0 2 * * ? *)",
  "Target": {
    "Arn": "arn:aws:states:...:stateMachine:cdbac-workflow",
    "RoleArn": "arn:aws:iam::...:role/EventBridgeRole"
  },
  "FlexibleTimeWindow": {
    "Mode": "OFF"
  }
}
```

**Alternative: Control-M sur AWS**
- BMC propose Control-M for AWS
- Permet migration incrémentale
- Coût de licence à considérer

---

## 5. Gestion des Procédures Stockées

### RDS SQL Server - Ce qui est POSSIBLE

✅ **Autorisé**:
- Exécution de procédures stockées T-SQL
- Logique métier complexe en SQL
- Transactions, triggers, fonctions
- Appel de procédures depuis Lambda/Batch

❌ **NON Autorisé**:
- `xp_cmdshell` (exécution commandes OS)
- Accès au système de fichiers local
- Installation de composants externes
- Accès shell direct

### Solution de Contournement

**Au lieu de**:
```sql
-- Dans Sybase/SQL Server on-premise
EXEC xp_cmdshell 'ksh /scripts/process.ksh'
```

**Utiliser**:
```python
# Lambda qui orchestre
def lambda_handler(event, context):
    # 1. Exécuter logique métier (ex-script KSH)
    result = process_business_logic()
    
    # 2. Appeler procédure stockée RDS
    conn = pymssql.connect(...)
    cursor = conn.cursor()
    cursor.callproc('sp_process_data', (result,))
    conn.commit()
```

---

## 6. Plan de Migration Recommandé

### Phase 1: Évaluation (2-4 semaines)
1. **Inventaire complet**
   - Cataloguer tous les scripts KSH
   - Identifier dépendances
   - Mesurer volumétrie (CPU, mémoire, durée)

2. **Analyse de complexité**
   - Scripts simples → Lambda
   - Scripts complexes → Batch/ECS
   - Workflows → Step Functions

3. **POC (Proof of Concept)**
   - Migrer 1-2 workflows critiques
   - Valider performance
   - Estimer coûts

### Phase 2: Migration Base de Données (4-8 semaines)
1. **Conversion schéma**
   - AWS Schema Conversion Tool (SCT)
   - Sybase → SQL Server

2. **Migration données**
   - AWS Database Migration Service (DMS)
   - Migration initiale + CDC (Change Data Capture)

3. **Tests**
   - Validation intégrité données
   - Tests performance

### Phase 3: Refactorisation Scripts (8-16 semaines)
1. **Conversion par vagues**
   - Vague 1: Scripts simples (Lambda)
   - Vague 2: Scripts batch (AWS Batch)
   - Vague 3: Orchestration (Step Functions)

2. **Tests parallèles**
   - Exécution AIX vs AWS
   - Comparaison résultats

### Phase 4: Cutover (2-4 semaines)
1. **Migration finale**
2. **Monitoring intensif**
3. **Support hypercare**

---

## 7. Estimation des Coûts

### Composants AWS

| Service | Usage Estimé | Coût Mensuel (USD) |
|---------|--------------|-------------------|
| RDS SQL Server (Multi-AZ) | db.r5.2xlarge | ~$2,000 |
| Lambda | 1M invocations/mois | ~$20 |
| AWS Batch (Fargate) | 100 jobs/jour, 1h chaque | ~$500 |
| Step Functions | 10K exécutions/mois | ~$25 |
| S3 Storage | 1TB | ~$23 |
| AWS Transfer Family | 2 endpoints | ~$440 |
| EventBridge | Inclus | $0 |
| **Total Estimé** | | **~$3,000-3,500/mois** |

*Note: Coûts indicatifs, à affiner selon volumétrie réelle*

---

## 8. Risques et Mitigation

| Risque | Impact | Mitigation |
|--------|--------|------------|
| Scripts KSH complexes difficiles à migrer | Élevé | POC précoce, considérer EC2 si nécessaire |
| Performance RDS vs Sybase | Moyen | Tests de charge, right-sizing instances |
| Dépendances cachées dans scripts | Élevé | Analyse statique, tests exhaustifs |
| Compétences équipe (KSH → Python/Lambda) | Moyen | Formation, support AWS Professional Services |
| Coûts dépassement | Moyen | Monitoring coûts, AWS Cost Explorer |

---

## 9. Recommandations Finales

### Approche Recommandée: **Refactorisation Progressive**

1. **Court terme (0-6 mois)**
   - Migrer base de données vers RDS SQL Server
   - Convertir scripts KSH simples vers Lambda
   - Utiliser EventBridge pour planification

2. **Moyen terme (6-12 mois)**
   - Refactoriser scripts complexes vers Batch/ECS
   - Implémenter Step Functions pour orchestration
   - Optimiser coûts et performance

3. **Long terme (12-24 mois)**
   - Modernisation complète (microservices, containers)
   - Considérer Aurora PostgreSQL (réduction coûts licence)
   - Automatisation CI/CD complète

### Alternative: **Migration Hybride avec Connectria**

Si timeline trop agressive:
- Garder AIX/Sybase chez Connectria (partenaire AWS)
- Connexion low-latency vers AWS
- Migration incrémentale sur 2-3 ans

---

## 10. Ressources AWS Officielles

### Documentation
1. **Migration AIX vers AWS**
   - https://aws.amazon.com/blogs/mt/migrating-aix-workloads-to-aws-how-to-get-started/

2. **Database Migration**
   - AWS Schema Conversion Tool: https://aws.amazon.com/dms/schema-conversion-tool/
   - AWS DMS: https://aws.amazon.com/dms/

3. **Orchestration**
   - Step Functions: https://docs.aws.amazon.com/step-functions/
   - EventBridge Scheduler: https://docs.aws.amazon.com/scheduler/

4. **Batch Processing**
   - AWS Batch: https://docs.aws.amazon.com/batch/
   - Lambda: https://docs.aws.amazon.com/lambda/

### Programmes AWS
- **AWS Database Freedom Program**: Financement pour migration vers open source
- **Database Migration Accelerator (DMA)**: Support pour migrations complexes
- **AWS Professional Services**: Accompagnement migration

---

## Conclusion

**La migration de scripts KSH vers AWS nécessite une refactorisation**, car:
1. RDS ne permet pas l'exécution de scripts shell
2. AWS propose des services natifs plus robustes (Lambda, Batch, Step Functions)
3. L'approche cloud-native améliore scalabilité, résilience et coûts

**Recommandation**: Engager AWS Professional Services ou un partenaire AWS pour:
- Assessment détaillé
- POC sur workflows critiques
- Plan de migration personnalisé
- Support durant la migration

**Timeline réaliste**: 12-18 mois pour migration complète avec refactorisation.
