from diagrams import Diagram, Cluster
from diagrams.aws.general import TraditionalServer
from diagrams.aws.compute import Batch
from diagrams.aws.network import DirectConnect, SiteToSiteVpn
from diagrams.aws.migration import TransferForSftp
from diagrams.aws.storage import S3, S3Glacier
from diagrams.aws.integration import Eventbridge

with Diagram("", show=False, direction="LR", 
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
    
    as400 >> dx >> transfer >> s3_raw
    sis >> vpn >> s3_raw
    controlm >> eventbridge >> s3_raw
