from diagrams import Diagram, Cluster
from diagrams.aws.general import TraditionalServer
from diagrams.aws.compute import Batch, Lambda
from diagrams.aws.network import DirectConnect, SiteToSiteVpn, VPC
from diagrams.aws.migration import TransferForSftp
from diagrams.aws.storage import S3, S3Glacier
from diagrams.aws.integration import Eventbridge, StepFunctions, SNS
from diagrams.aws.analytics import Glue, GlueDataCatalog
from diagrams.aws.database import RDS, Aurora, DMS
from diagrams.aws.security import SecretsManager, IAM, KMS, WAF
from diagrams.aws.management import Cloudwatch, Cloudtrail, CloudwatchAlarm, Cloudformation
from diagrams.aws.devtools import Codepipeline, Codebuild

with Diagram("", show=False, direction="LR", filename="aws_cdbac_architecture",
             graph_attr={"fontsize": "32", "dpi": "96", "nodesep": "0.6", "ranksep": "0.8", "pad": "0.5"},
             node_attr={"fontsize": "16", "width": "1.1", "height": "0.6"},
             edge_attr={"fontsize": "15"}):
    
    with Cluster("Sources", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        as400 = TraditionalServer("AS400")
        sis = TraditionalServer("SIS OSS")
        controlm = Batch("Control-M")
    
    with Cluster("Connectivité", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        dx = DirectConnect("Direct Connect")
        vpn = SiteToSiteVpn("VPN")
    
    with Cluster("Ingestion", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        transfer = TransferForSftp("Transfer Family")
        s3_raw = S3("Raw Input")
        s3_proc = S3("Processed")
        s3_arch = S3Glacier("Archive")
        eventbridge = Eventbridge("EventBridge")
    
    with Cluster("Transformation", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        glue_catalog = GlueDataCatalog("Glue Catalog")
        glue_jobs = Glue("Glue Jobs")
        lambda_fn = Lambda("Lambda")
        stepfn = StepFunctions("Step Functions")
    
    with Cluster("Stockage", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        rds = RDS("SQL Server")
        aurora = Aurora("Aurora")
        dms = DMS("DMS")
        secrets = SecretsManager("Secrets")
    
    with Cluster("Distribution", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        s3_midas = S3("MIDAS")
        s3_dwh = S3("DWH")
        s3_smart = S3("SmartStream")
        s3_geac = S3("GEAC")
        s3_sap = S3("SAP")
        lambda_out = Lambda("Output")
        sns = SNS("SNS")
    
    with Cluster("Observabilité", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        cw = Cloudwatch("CloudWatch")
        trail = Cloudtrail("CloudTrail")
        alarms = CloudwatchAlarm("Alarms")
    
    with Cluster("Sécurité", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        vpc = VPC("VPC")
        iam = IAM("IAM")
        kms = KMS("KMS")
        waf = WAF("WAF")
    
    with Cluster("IaC", graph_attr={"fontsize": "15", "style": "bold", "margin": "30"}):
        cfn = Cloudformation("CloudFormation")
        pipeline = Codepipeline("CodePipeline")
        build = Codebuild("CodeBuild")
    
    as400 >> dx >> transfer >> s3_raw
    sis >> vpn >> s3_raw
    controlm >> eventbridge
    s3_raw >> eventbridge >> stepfn
    s3_raw >> glue_catalog
    stepfn >> glue_jobs >> s3_proc
    stepfn >> lambda_fn >> s3_proc
    s3_proc >> s3_arch
    glue_jobs >> rds
    glue_jobs >> aurora
    dms >> rds
    secrets >> rds
    rds >> lambda_out
    lambda_out >> [s3_midas, s3_dwh, s3_smart, s3_geac, s3_sap]
    lambda_out >> sns
    [glue_jobs, lambda_fn, rds] >> cw
    [s3_raw, rds, glue_jobs] >> trail
    cw >> alarms
    vpc >> [rds, glue_jobs]
    iam >> [glue_jobs, lambda_fn]
    kms >> [s3_raw, rds]
    cfn >> vpc
    pipeline >> build >> glue_jobs
