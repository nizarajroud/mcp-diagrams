from diagrams import Diagram, Cluster, Edge
from diagrams.aws.general import TraditionalServer, User
from diagrams.aws.network import DirectConnect, VPC, PrivateSubnet, PublicSubnet, APIGateway, CloudFront
from diagrams.aws.compute import Lambda, Fargate
from diagrams.aws.database import Dynamodb, RDS
from diagrams.aws.storage import S3
from diagrams.aws.integration import Eventbridge, SQS, SNS
from diagrams.aws.devtools import Codepipeline, Codebuild, Codecommit
from diagrams.aws.security import IAM, KMS, SecretsManager, WAF, Cognito, SecurityHub, Guardduty
from diagrams.aws.management import Cloudwatch, Cloudtrail, Config, Organizations, ControlTower, CloudwatchAlarm
from diagrams.aws.analytics import Athena

with Diagram("", show=False, direction="LR", filename="serverless_architecture",
             graph_attr={"fontsize": "32", "dpi": "96", "nodesep": "0.6", "ranksep": "0.8", "pad": "0.5"},
             node_attr={"fontsize": "16", "width": "1.1", "height": "0.6"},
             edge_attr={"fontsize": "15"}):
    
    with Cluster("On-Premise", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        onprem = TraditionalServer("Data Center")
        users = User("Users")
    
    with Cluster("Connectivité", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        dx = DirectConnect("Direct Connect")
    
    with Cluster("Périmètre AWS", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        
        with Cluster("Landing Zone", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            orgs = Organizations("Organizations")
            ct = ControlTower("Control Tower")
        
        with Cluster("Gouvernance", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            config = Config("Config")
            trail = Cloudtrail("CloudTrail")
            cw = Cloudwatch("CloudWatch")
            alarms = CloudwatchAlarm("Alarms")
            athena = Athena("Athena")
        
        with Cluster("Sécurité", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            iam = IAM("IAM")
            kms = KMS("KMS")
            secrets = SecretsManager("Secrets Manager")
            waf = WAF("WAF")
            cognito = Cognito("Cognito")
            sechub = SecurityHub("Security Hub")
            gd = Guardduty("GuardDuty")
        
        with Cluster("CI/CD Pipeline", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            repo = Codecommit("CodeCommit")
            pipeline = Codepipeline("CodePipeline")
            build = Codebuild("CodeBuild")
        
        with Cluster("Network", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            vpc = VPC("VPC")
            pub_subnet = PublicSubnet("Public Subnet")
            priv_subnet = PrivateSubnet("Private Subnet")
        
        with Cluster("Serverless Application", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
            cf = CloudFront("CloudFront")
            apigw = APIGateway("API Gateway")
            lambda1 = Lambda("Lambda Functions")
            fargate = Fargate("Fargate")
            
            with Cluster("Data", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
                ddb = Dynamodb("DynamoDB")
                s3 = S3("S3")
                rds = RDS("RDS Aurora")
            
            with Cluster("Integration", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
                eb = Eventbridge("EventBridge")
                sqs = SQS("SQS")
                sns = SNS("SNS")
    
    onprem >> dx >> vpc
    users >> cf
    
    orgs >> ct
    ct >> [config, iam, vpc]
    
    [vpc, lambda1, s3, rds] >> trail
    [vpc, lambda1, s3] >> cw
    cw >> alarms
    trail >> athena
    
    [vpc, lambda1, apigw] >> sechub
    vpc >> gd
    iam >> [lambda1, fargate, pipeline]
    kms >> [s3, rds, secrets]
    cognito >> apigw
    
    repo >> pipeline >> build >> lambda1
    build >> fargate
    
    vpc >> [pub_subnet, priv_subnet]
    pub_subnet >> apigw
    priv_subnet >> [lambda1, fargate, rds]
    
    cf >> waf >> apigw
    apigw >> lambda1
    lambda1 >> [ddb, s3, rds]
    lambda1 >> eb
    eb >> [sqs, lambda1]
    sqs >> lambda1
    lambda1 >> sns
    apigw >> fargate
    fargate >> [ddb, rds]
    secrets >> [lambda1, fargate]
