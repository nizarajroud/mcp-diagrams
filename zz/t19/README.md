# Système de Reconnaissance d'Images AWS - Guide de Démarrage Rapide

## 📋 Contenu du Projet

Ce projet contient l'architecture complète d'un système de reconnaissance d'images automatisé sur AWS.

### Fichiers inclus:
- `aws_image_recognition_complete.png` - Diagramme d'architecture complet
- `ARCHITECTURE_DOCUMENTATION.md` - Documentation technique détaillée (16 sections)
- `README.md` - Ce fichier

---

## 🏗️ Architecture Overview

Le système est composé de 11 zones fonctionnelles principales:

1. **Ingestion** - API Gateway, S3, IoT Core, Kinesis Video Streams
2. **Validation** - Lambda, SQS, EventBridge
3. **AI Services** - Rekognition, Textract, SageMaker, Bedrock
4. **Orchestration** - Step Functions
5. **Processing** - Lambda, Batch, ECS
6. **Storage** - DynamoDB, Aurora, ElastiCache, S3
7. **Analytics** - OpenSearch, QuickSight
8. **Distribution** - CloudFront, API Gateway
9. **Security** - KMS, IAM
10. **Monitoring** - CloudWatch, CloudTrail

---

## 🚀 Déploiement Rapide

### Prérequis
```bash
- AWS CLI configuré
- AWS CDK ou Terraform installé
- Compte AWS avec permissions appropriées
- Budget: ~$4,000-5,000/mois pour 10,000 images/jour
```

### Étapes de déploiement

#### Option 1: AWS CDK (Recommandé)
```bash
# Installer CDK
npm install -g aws-cdk

# Cloner et déployer
git clone <repo>
cd image-recognition-stack
npm install
cdk bootstrap
cdk deploy --all
```

#### Option 2: CloudFormation
```bash
# Déployer le stack principal
aws cloudformation create-stack \
  --stack-name image-recognition \
  --template-body file://cloudformation/main.yaml \
  --capabilities CAPABILITY_IAM

# Attendre la complétion
aws cloudformation wait stack-create-complete \
  --stack-name image-recognition
```

#### Option 3: Terraform
```bash
# Initialiser Terraform
terraform init

# Planifier le déploiement
terraform plan -out=tfplan

# Appliquer
terraform apply tfplan
```

---

## 📊 Utilisation

### Upload d'une image via API

```bash
# Obtenir l'URL de l'API
API_URL=$(aws cloudformation describe-stacks \
  --stack-name image-recognition \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' \
  --output text)

# Upload image
curl -X POST $API_URL/images \
  -H "Content-Type: image/jpeg" \
  -H "x-api-key: YOUR_API_KEY" \
  --data-binary @image.jpg
```

### Upload direct vers S3

```bash
# Upload vers bucket raw
aws s3 cp image.jpg s3://image-recognition-raw/images/$(date +%Y/%m/%d)/

# Le traitement démarre automatiquement
```

### Récupérer les résultats

```bash
# Via API
curl $API_URL/images/{image_id} \
  -H "x-api-key: YOUR_API_KEY"

# Via DynamoDB
aws dynamodb get-item \
  --table-name ImageResults \
  --key '{"image_id": {"S": "YOUR_IMAGE_ID"}}'
```

### Recherche d'images

```bash
# Recherche par label
curl "$API_URL/images/search?label=cat&confidence=0.8" \
  -H "x-api-key: YOUR_API_KEY"

# Recherche par similarité (OpenSearch)
curl -X POST "$OPENSEARCH_ENDPOINT/images/_search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": {
      "knn": {
        "embedding": {
          "vector": [0.1, 0.2, ...],
          "k": 10
        }
      }
    }
  }'
```

---

## 🔧 Configuration

### Variables d'environnement

```bash
# Lambda Validation
CONFIDENCE_THRESHOLD=0.8
MAX_IMAGE_SIZE=15728640  # 15 MB
MIN_IMAGE_SIZE=102400    # 100 KB
SUPPORTED_FORMATS=jpg,jpeg,png,tiff

# Step Functions
WORKFLOW_TIMEOUT=900  # 15 minutes
MAX_RETRIES=3

# DynamoDB
TABLE_NAME=ImageResults
TTL_DAYS=90

# S3
RAW_BUCKET=image-recognition-raw
PROCESSED_BUCKET=image-recognition-processed
```

### Ajustement des coûts

Pour réduire les coûts:

```bash
# Désactiver services non essentiels
- Bedrock (si pas besoin de vision multimodale)
- Aurora (utiliser uniquement DynamoDB)
- ElastiCache (si cache pas critique)

# Optimiser compute
- Réduire mémoire Lambda: 1024 MB → 512 MB
- Utiliser Spot pour Batch: 70% économie
- Réduire instances OpenSearch

# Optimiser storage
- Lifecycle S3 plus agressif: 30j → 7j
- Compression images: JPEG → WebP
- Suppression automatique après traitement
```

---

## 📈 Monitoring

### Dashboards CloudWatch

Accéder aux dashboards:
```bash
# URL du dashboard
aws cloudwatch get-dashboard \
  --dashboard-name ImageRecognitionOverview
```

### Métriques clés à surveiller

```
✓ ImagesProcessedPerMinute > 100
✓ AverageProcessingTime < 15s
✓ ErrorRate < 1%
✓ QueueDepth < 500
✓ CostPerImage < $0.50
```

### Alarmes configurées

```
⚠️ ErrorRate > 5% → SNS notification
⚠️ ProcessingTime > 30s → Auto-scaling
⚠️ QueueDepth > 1000 → Capacity increase
⚠️ DailyCost > Budget → Team alert
```

---

## 🔒 Sécurité

### Checklist de sécurité

- [x] Chiffrement S3 avec KMS
- [x] Chiffrement DynamoDB
- [x] Chiffrement Aurora
- [x] IAM roles avec moindre privilège
- [x] API Gateway avec API Keys
- [x] CloudTrail activé
- [x] VPC Endpoints pour services
- [x] WAF sur CloudFront
- [x] Secrets Manager pour credentials
- [x] MFA pour opérations critiques

### Conformité RGPD

```bash
# Anonymiser une image
aws lambda invoke \
  --function-name anonymize-faces \
  --payload '{"imageId": "123"}' \
  response.json

# Supprimer données utilisateur (droit à l'oubli)
aws lambda invoke \
  --function-name delete-user-data \
  --payload '{"userId": "user123"}' \
  response.json
```

---

## 🧪 Tests

### Tests unitaires

```bash
# Lambda functions
cd lambda/validation
pytest tests/ -v

# Step Functions
cd step-functions
python test_workflow.py
```

### Tests d'intégration

```bash
# Test end-to-end
./scripts/integration-test.sh

# Test de charge
locust -f tests/load_test.py --host=$API_URL
```

### Tests de performance

```bash
# Benchmark: 1000 images
./scripts/benchmark.sh 1000

# Résultats attendus:
# - Throughput: 100+ images/min
# - Latence p50: < 10s
# - Latence p99: < 30s
# - Taux d'erreur: < 1%
```

---

## 🐛 Troubleshooting

### Problèmes courants

#### 1. Images non traitées
```bash
# Vérifier SQS queue
aws sqs get-queue-attributes \
  --queue-url $QUEUE_URL \
  --attribute-names ApproximateNumberOfMessages

# Vérifier Lambda errors
aws logs tail /aws/lambda/validation-lambda --follow
```

#### 2. Latence élevée
```bash
# Analyser X-Ray traces
aws xray get-trace-summaries \
  --start-time $(date -u -d '1 hour ago' +%s) \
  --end-time $(date -u +%s)

# Vérifier Step Functions
aws stepfunctions list-executions \
  --state-machine-arn $STATE_MACHINE_ARN \
  --status-filter RUNNING
```

#### 3. Coûts élevés
```bash
# Analyser coûts par service
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity DAILY \
  --metrics BlendedCost \
  --group-by Type=SERVICE

# Top services coûteux
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=SERVICE \
  | jq '.ResultsByTime[].Groups | sort_by(.Metrics.BlendedCost.Amount) | reverse | .[0:5]'
```

---

## 📚 Documentation Complète

Pour la documentation technique détaillée, consultez:
- **[ARCHITECTURE_DOCUMENTATION.md](./ARCHITECTURE_DOCUMENTATION.md)** - 16 sections couvrant tous les aspects

Sections principales:
1. Ingestion des images
2. Validation et preprocessing
3. Services de reconnaissance (Rekognition, Textract, SageMaker, Bedrock)
4. Orchestration des workflows
5. Traitement et enrichissement
6. Stockage des résultats
7. Recherche et analytics
8. Distribution et API
9. Sécurité et conformité
10. Monitoring et alertes
11. Optimisation des coûts
12. Scalabilité
13. Disaster recovery
14. Déploiement (CDK, CloudFormation, Terraform)
15. Tests et validation
16. Évolutions futures

---

## 💰 Estimation des Coûts

### Coûts mensuels (10,000 images/jour)

| Service | Coût mensuel |
|---------|--------------|
| S3 Storage | $50 |
| Lambda | $200 |
| Step Functions | $100 |
| Rekognition | $1,200 |
| Textract | $800 |
| SageMaker | $500 |
| DynamoDB | $150 |
| Aurora | $300 |
| ElastiCache | $200 |
| OpenSearch | $400 |
| CloudFront | $100 |
| Autres | $130 |
| **TOTAL** | **~$4,130** |

### Optimisation pour budget réduit

**Configuration minimale (~$1,500/mois):**
- Supprimer: Aurora, ElastiCache, Bedrock
- Réduire: OpenSearch (1 node), SageMaker (on-demand)
- Utiliser: Spot instances, S3 Intelligent-Tiering

---

## 🤝 Support

### Ressources AWS
- [AWS Support](https://console.aws.amazon.com/support/)
- [AWS Architecture Center](https://aws.amazon.com/architecture/)
- [AWS Well-Architected Tool](https://console.aws.amazon.com/wellarchitected/)

### Formation
- [AWS Training](https://aws.amazon.com/training/)
- [AWS Certification](https://aws.amazon.com/certification/)

### Communauté
- [AWS Forums](https://forums.aws.amazon.com/)
- [AWS re:Post](https://repost.aws/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/amazon-web-services)

---

## 📝 Licence

Ce projet est fourni à titre d'exemple d'architecture. Adaptez-le selon vos besoins spécifiques.

---

## 🔄 Mises à jour

**Version 1.0** (Janvier 2024)
- Architecture initiale
- Support Rekognition, Textract, SageMaker, Bedrock
- Pipeline complet de traitement
- Documentation complète

**Prochaines versions:**
- Q2 2024: Recherche par similarité avancée
- Q3 2024: Edge computing avec Wavelength
- Q4 2024: IA générative

---

**Pour toute question, consultez la documentation complète ou contactez l'équipe architecture.**
