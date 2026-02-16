from diagrams import Diagram, Cluster, Edge
from diagrams.aws.general import TraditionalServer
from diagrams.aws.compute import Compute, Lambda
from diagrams.aws.network import DirectConnect, VPC
from diagrams.aws.migration import TransferForSftp
from diagrams.aws.integration import Eventbridge, SNS, StepFunctions
from diagrams.aws.storage import S3, S3Glacier
from diagrams.aws.analytics import Glue, GlueDataCatalog
from diagrams.aws.database import RDSSqlServerInstance, DMS
from diagrams.aws.security import SecretsManager, IAM, KMS, WAF
from diagrams.aws.management import Cloudwatch, Cloudtrail, CloudwatchAlarm, Cloudformation
from diagrams.aws.devtools import Codepipeline

# Paramètres optimisés pour éviter le chevauchement
graph_attr = {
    "fontsize": "40", 
    "dpi": "300", 
    "bgcolor": "white",
    "splines": "ortho",  # Lignes orthogonales pour éviter les chevauchements
    "nodesep": "1.5",    # Espacement horizontal entre nœuds
    "ranksep": "2.0",    # Espacement vertical entre rangs
    "pad": "1.0"         # Marge autour du diagramme
}

node_attr = {
    "fontsize": "12",      # Réduit de 16 à 12 pour éviter débordement
    "width": "2.5",        # Réduit de 3.0 à 2.5
    "height": "2.5",       # Réduit de 3.0 à 2.5
    "fontname": "Arial", 
    "fontcolor": "#000000",
    "margin": "0.3"        # Marge interne pour le texte
}

edge_attr = {
    "fontsize": "11",      # Réduit de 14 à 11
    "fontname": "Arial", 
    "fontcolor": "#000000", 
    "penwidth": "2.0",     # Réduit de 2.5 à 2.0
    "labeldistance": "2.5", # Distance du label par rapport à l'edge
    "labelangle": "0"       # Angle du label
}

with Diagram("CDBAC Modernization - Architecture AWS", 
             show=False, 
             direction="LR", 
             graph_attr=graph_attr, 
             node_attr=node_attr, 
             edge_attr=edge_attr, 
             outformat="png"):
    
    with Cluster("Sources On-Premise", graph_attr={"bgcolor": "#E8E8E8"}):
        as400 = TraditionalServer("AS400 Mainframe\n4.5+ GB files")
        sis = TraditionalServer("SIS OSS\nTIF SLA: 23h00")
        ctrlm = Compute("Control-M V21\nAWS 22h-03h\n06h-09h")
        dc = DirectConnect("Direct Connect\n/ VPN")
    
    with Cluster("Ingestion AWS", graph_attr={"bgcolor": "#D6EAF8"}):
        tfam = TransferForSftp("Transfer Family\nSFTP Endpoint")
        eb = Eventbridge("EventBridge\nS3 PutObject")
        with Cluster("S3 Buckets"):
            s3raw = S3("raw-input\n/tif /as400\n30d→Intelligent")
            s3proc = S3("processed")
            s3arch = S3Glacier("archive\nGlacier Deep")
    
    with Cluster("Transformation ETL", graph_attr={"bgcolor": "#FADBD8"}):
        gcat = GlueDataCatalog("Glue Catalog\nTIF/AS400 schemas")
        gjob = Glue("Glue Jobs\n6 PySpark\n150 Shell→Python")
        lam = Lambda("Lambda\nValidation\n10GB 15min")
        sf = StepFunctions("Step Functions\nOrchestration\nRetry Logic")
    
    with Cluster("Data Storage", graph_attr={"bgcolor": "#D5F4E6"}):
        rds = RDSSqlServerInstance("RDS SQL Server\nMulti-AZ HA\nr6i.4xlarge\n128GB 1TB\n10K IOPS")
        dms = DMS("DMS\nSybase→RDS\nCDC")
        sec = SecretsManager("Secrets Mgr\n90d rotation")
        rr = RDSSqlServerInstance("Read Replica\nReporting")
    
    with Cluster("Distribution Output", graph_attr={"bgcolor": "#FCF3CF"}):
        with Cluster("Output Buckets"):
            s3m = S3("midas")
            s3d = S3("dwh")
            s3s = S3("smartstream")
            s3g = S3("geac")
            s3p = S3("sap")
        lcon = Lambda("Connectors\nFormat Convert")
        sns = SNS("SNS\nAlerts SLA")
    
    with Cluster("Observability", graph_attr={"bgcolor": "#E8DAEF"}):
        cw = Cloudwatch("CloudWatch\nLogs Metrics\nDashboards")
        ct = Cloudtrail("CloudTrail\nAudit 7yr")
        al = CloudwatchAlarm("Alarms\nSLA Capacity")
    
    with Cluster("Security", graph_attr={"bgcolor": "#FADBD8"}):
        vpc = VPC("VPC\nPrivate/Public\nSubnets")
        iam = IAM("IAM\nRoles\nLeast Privilege")
        kms = KMS("KMS\nSSE-KMS TDE\nAnnual Rotation")
        waf = WAF("WAF\nRate Limit")
    
    with Cluster("IaC"):
        cf = Cloudformation("Terraform\nDEV/TEST/PROD")
        cp = Codepipeline("CodePipeline\nCI/CD Tests")
    
    # Connexions avec labels optimisés
    as400 >> Edge(label="MFT Sidecar\nMurex DAS\nSLA: 01h00") >> dc
    sis >> Edge(label="TIF Files") >> dc
    ctrlm >> Edge(label="Orchestration") >> eb
    
    dc >> tfam >> s3raw
    s3raw >> eb >> sf
    
    s3raw >> Edge(label="Extract") >> gjob
    s3raw >> Edge(label="Validate") >> lam
    gjob >> gcat
    gjob >> s3proc
    lam >> s3proc
    sf >> gjob
    sf >> lam
    
    s3proc >> Edge(label="Load") >> rds
    dms >> Edge(label="Migrate") >> rds
    sec >> Edge(label="Credentials") >> rds
    rds >> Edge(label="Replicate") >> rr
    
    rds >> Edge(label="GL Txn\nBalances") >> s3m
    rds >> s3d
    rds >> s3s
    rds >> s3g
    rds >> s3p
    
    s3m >> lcon
    s3d >> lcon
    s3s >> lcon
    lcon >> sns
    
    s3raw >> Edge(label="30 days") >> s3arch
    
    gjob >> Edge(label="Logs") >> cw
    lam >> cw
    rds >> cw
    cw >> al
    al >> Edge(label="Notify") >> sns
    
    vpc >> Edge(label="Network") >> rds
    vpc >> gjob
    iam >> Edge(label="Permissions") >> gjob
    iam >> lam
    kms >> Edge(label="Encrypt") >> s3raw
    kms >> rds
    
    cf >> Edge(label="Provision") >> vpc
    cp >> Edge(label="Deploy") >> gjob