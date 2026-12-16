"""Single source of truth for the NOC service topology: tiers, owners, dependencies and the business services built on them.

Pure data (no API calls). Used by build/upgrade_services.py to configure PagerDuty and by export_topology.py to publish a diagram.
All names are fictional.
"""
GROUPS = {
    "Customer Experience": ["Checkout API", "Web Storefront", "Search", "Mobile Backend"],
    "Platform": ["Auth Service", "Payments Gateway", "Message Queue", "Kubernetes Cluster"],
    "Data": ["Primary Database", "Data Pipeline", "Cache Layer"],
    "Network & Edge": ["CDN", "Load Balancers", "DNS", "VPN Gateway"],
    "Security & Ops": ["SIEM", "Endpoint Protection", "CI/CD Pipeline"],
}
# Group-level business services (one per group, linked straight to the group's services). The status page maps to these.
GROUP_BIZ = {"Customer Experience": "Customer Experience", "Platform": "Platform", "Data": "Data",
             "Network & Edge": "Network and Edge", "Security & Ops": "Security and Ops"}
PURPOSE = {
    "Checkout API": "Customer-facing checkout and order submission API", "Web Storefront": "Public web storefront and product pages",
    "Search": "Product search and catalog discovery", "Mobile Backend": "Backend services for the iOS and Android apps",
    "Auth Service": "Sign-in, tokens and session management", "Payments Gateway": "Card and wallet payment authorization",
    "Message Queue": "Asynchronous messaging between platform services", "Kubernetes Cluster": "Shared container platform for production workloads",
    "Primary Database": "Primary transactional database cluster", "Data Pipeline": "Batch and streaming ingestion pipelines",
    "Cache Layer": "Distributed in-memory cache", "CDN": "Content delivery network and edge caching",
    "Load Balancers": "Public and internal load balancing tier", "DNS": "Authoritative and recursive DNS",
    "VPN Gateway": "Remote access and site-to-site VPN", "SIEM": "Security event collection and correlation",
    "Endpoint Protection": "Endpoint detection and response coverage", "CI/CD Pipeline": "Build, test and release automation",
}
# service -> (tier, owning group). Tier drives SLO, urgency model and ack timeout.
TIER = {"Checkout API": 1, "Payments Gateway": 1, "Auth Service": 1, "Primary Database": 1, "Web Storefront": 1, "Mobile Backend": 1,
        "DNS": 1, "Load Balancers": 1, "CDN": 1, "Search": 2, "Message Queue": 2, "Kubernetes Cluster": 2, "Data Pipeline": 2,
        "Cache Layer": 2, "VPN Gateway": 2, "SIEM": 2, "Endpoint Protection": 3, "CI/CD Pipeline": 3}
OWNER = {"Customer Experience": "Digital Commerce Engineering", "Platform": "Platform Engineering", "Data": "Data Platform",
         "Network & Edge": "Network Engineering", "Security & Ops": "Security Operations"}
OWNER_OVERRIDE = {"CI/CD Pipeline": "Release Engineering"}
SLO = {1: "99.95", 2: "99.9", 3: "99.5"}

# dependent -> the services it needs in order to work
DEPS = {
    "Checkout API": ["Payments Gateway", "Primary Database", "Cache Layer", "Auth Service"],
    "Web Storefront": ["Search", "CDN", "Checkout API", "Load Balancers"],
    "Search": ["Primary Database", "Data Pipeline"],
    "Mobile Backend": ["Auth Service", "Checkout API", "Load Balancers"],
    "Auth Service": ["Primary Database", "Cache Layer"],
    "Payments Gateway": ["Message Queue", "Primary Database"],
    "Message Queue": ["Kubernetes Cluster"],
    "Kubernetes Cluster": ["DNS"],
    "Data Pipeline": ["Message Queue", "Primary Database"],
    "Cache Layer": ["Kubernetes Cluster"],
    "CDN": ["DNS"], "Load Balancers": ["DNS"], "VPN Gateway": ["DNS"],
    "SIEM": ["Message Queue"], "Endpoint Protection": ["SIEM"], "CI/CD Pipeline": ["Kubernetes Cluster"],
}
# customer-facing outcomes built on top of the technical services
BIZ = {
    "Online Checkout": ("Customers can find products, pay and receive an order confirmation.", ["Web Storefront", "Checkout API", "Payments Gateway", "Auth Service"]),
    "Customer Sign-in and Accounts": ("Customers can sign in and manage their account on web and mobile.", ["Auth Service", "Mobile Backend", "Cache Layer"]),
    "Product Search and Discovery": ("Customers can search and browse the catalog quickly.", ["Search", "Data Pipeline", "CDN"]),
    "Security Monitoring": ("Security events are collected, correlated and endpoints are protected.", ["SIEM", "Endpoint Protection", "VPN Gateway"]),
    "Release and Delivery": ("Engineering can build, test and ship changes safely.", ["CI/CD Pipeline", "Kubernetes Cluster"]),
}
