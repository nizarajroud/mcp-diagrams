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

graph_attr = {
    "fontsize": "40", 
    "dpi": "300", 
    "bgcolor": "white",
    "splines": "curved",
    "nodesep": "2.5",
    "ranksep": "3.0",
    "pad": "1.5"
}

node_attr = {
    "fontsize": "11",
    "width": "2.0",
    "height": "2.0",
    "fontname": "Arial", 
    "fontcolor": "#000000",
    "margin": "0.2"
}

edge_attr = {
    "fontsize": "7",
    "fontname": "Arial", 
    "fontcolor": "#000000", 
    "penwidth": "1.5",
    "labeldistance": "5.0",
    "labelangle": "0"
}

with Diagram("CDBAC Modernization - Architecture AWS", 
             show=False, 
             direction="LR", 
             graph_attr=graph_attr, 
             node_attr=node_attr, 
             edge_attr=edge_attr, 
             outformat="png"):
    
    with Cluster("Sources On-Premise", graph_attr={"bgcolor": "#E8E8E8"}):
        as400 = TraditionalServer("AS400")
        sis = TraditionalServer("SIS OSS")
        ctrlm = Compute("Control-M")
        dc = DirectConnect("Direct Connect")
    
    with Cluster("Ingestion AWS", graph_attr={"bgcolor": "#D6EAF8"}):
        tfam = TransferForSftp("Transfer Family")
        eb = Eventbridge("EventBridge")
        with Cluster("S3 Buckets"):
            s3raw = S3("raw-input")
            s3proc = S3("processed")
            s3arch = S3Glacier("archive")
    
    with Cluster("Transformation ETL", graph_attr={"bgcolor": "#FADBD8"}):
        gcat = GlueDataCatalog("Catalog")
        gjob = Glue("Glue")
        lam = Lambda("Lambda")
        sf = StepFunctions("Step Functions")
    
    with Cluster("Data Storage", graph_attr={"bgcolor": "#D5F4E6"}):
        rds = RDSSqlServerInstance("RDS SQL")
        dms = DMS("DMS")
        sec = SecretsManager("Secrets")
        rr = RDSSqlServerInstance("Replica")
    
    with Cluster("Distribution Output", graph_attr={"bgcolor": "#FCF3CF"}):
        with Cluster("Output Buckets"):
            s3m = S3("midas")
            s3d = S3("dwh")
            s3s = S3("smartstream")
            s3g = S3("geac")
            s3p = S3("sap")
        lcon = Lambda("Connectors")
        sns = SNS("SNS")
    
    with Cluster("Observability", graph_attr={"bgcolor": "#E8DAEF"}):
        cw = Cloudwatch("CloudWatch")
        ct = Cloudtrail("CloudTrail")
        al = CloudwatchAlarm("Alarms")
    
    with Cluster("Security", graph_attr={"bgcolor": "#FADBD8"}):
        vpc = VPC("VPC")
        iam = IAM("IAM")
        kms = KMS("KMS")
        waf = WAF("WAF")
    
    with Cluster("IaC"):
        cf = Cloudformation("Terraform")
        cp = Codepipeline("CodePipeline")
    
    as400 >> dc
    sis >> dc
    ctrlm >> eb
    
    dc >> tfam >> s3raw
    s3raw >> eb >> sf
    
    s3raw >> gjob
    s3raw >> lam
    gjob >> gcat
    gjob >> s3proc
    lam >> s3proc
    sf >> gjob
    sf >> lam
    
    s3proc >> rds
    dms >> rds
    sec >> rds
    rds >> rr
    
    rds >> s3m
    rds >> s3d
    rds >> s3s
    rds >> s3g
    rds >> s3p
    
    s3m >> lcon
    s3d >> lcon
    s3s >> lcon
    lcon >> sns
    
    s3raw >> s3arch
    
    gjob >> cw
    lam >> cw
    rds >> cw
    cw >> al
    al >> sns
    
    vpc >> rds
    vpc >> gjob
    iam >> gjob
    iam >> lam
    kms >> s3raw
    kms >> rds
    
    cf >> vpc
    cp >> gjob
