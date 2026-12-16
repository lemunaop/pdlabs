# NOC service topology

The service map behind a NOC status board: 18 services in 5 groups, 28 service-to-service dependencies and 5 customer-facing business services built on top of them, plus 5 group-level roll-ups.

All services, owners and numbers are fictional.

## Diagram

Arrows point from a service to what it depends on. Colour shows the tier: green is tier 1, amber is tier 2, grey is tier 3, blue pills are business services.

```mermaid
flowchart TD
  %% arrows point from a service to what it depends on
  subgraph biz["Customer-facing business services"]
    b_online_checkout(["Online Checkout"])
    b_customer_sign_in_and_accounts(["Customer Sign-in and Accounts"])
    b_product_search_and_discovery(["Product Search and Discovery"])
    b_security_monitoring(["Security Monitoring"])
    b_release_and_delivery(["Release and Delivery"])
  end
  subgraph g_customerexperience["Customer Experience"]
    n_checkout_api["Checkout API<br/>Tier 1"]
    n_web_storefront["Web Storefront<br/>Tier 1"]
    n_search["Search<br/>Tier 2"]
    n_mobile_backend["Mobile Backend<br/>Tier 1"]
  end
  subgraph g_platform["Platform"]
    n_auth_service["Auth Service<br/>Tier 1"]
    n_payments_gateway["Payments Gateway<br/>Tier 1"]
    n_message_queue["Message Queue<br/>Tier 2"]
    n_kubernetes_cluster["Kubernetes Cluster<br/>Tier 2"]
  end
  subgraph g_data["Data"]
    n_primary_database["Primary Database<br/>Tier 1"]
    n_data_pipeline["Data Pipeline<br/>Tier 2"]
    n_cache_layer["Cache Layer<br/>Tier 2"]
  end
  subgraph g_networkedge["Network & Edge"]
    n_cdn["CDN<br/>Tier 1"]
    n_load_balancers["Load Balancers<br/>Tier 1"]
    n_dns["DNS<br/>Tier 1"]
    n_vpn_gateway["VPN Gateway<br/>Tier 2"]
  end
  subgraph g_securityops["Security & Ops"]
    n_siem["SIEM<br/>Tier 2"]
    n_endpoint_protection["Endpoint Protection<br/>Tier 3"]
    n_ci_cd_pipeline["CI/CD Pipeline<br/>Tier 3"]
  end
  b_online_checkout --> n_web_storefront
  b_online_checkout --> n_checkout_api
  b_online_checkout --> n_payments_gateway
  b_online_checkout --> n_auth_service
  b_customer_sign_in_and_accounts --> n_auth_service
  b_customer_sign_in_and_accounts --> n_mobile_backend
  b_customer_sign_in_and_accounts --> n_cache_layer
  b_product_search_and_discovery --> n_search
  b_product_search_and_discovery --> n_data_pipeline
  b_product_search_and_discovery --> n_cdn
  b_security_monitoring --> n_siem
  b_security_monitoring --> n_endpoint_protection
  b_security_monitoring --> n_vpn_gateway
  b_release_and_delivery --> n_ci_cd_pipeline
  b_release_and_delivery --> n_kubernetes_cluster
  n_checkout_api --> n_payments_gateway
  n_checkout_api --> n_primary_database
  n_checkout_api --> n_cache_layer
  n_checkout_api --> n_auth_service
  n_web_storefront --> n_search
  n_web_storefront --> n_cdn
  n_web_storefront --> n_checkout_api
  n_web_storefront --> n_load_balancers
  n_search --> n_primary_database
  n_search --> n_data_pipeline
  n_mobile_backend --> n_auth_service
  n_mobile_backend --> n_checkout_api
  n_mobile_backend --> n_load_balancers
  n_auth_service --> n_primary_database
  n_auth_service --> n_cache_layer
  n_payments_gateway --> n_message_queue
  n_payments_gateway --> n_primary_database
  n_message_queue --> n_kubernetes_cluster
  n_kubernetes_cluster --> n_dns
  n_data_pipeline --> n_message_queue
  n_data_pipeline --> n_primary_database
  n_cache_layer --> n_kubernetes_cluster
  n_cdn --> n_dns
  n_load_balancers --> n_dns
  n_vpn_gateway --> n_dns
  n_siem --> n_message_queue
  n_endpoint_protection --> n_siem
  n_ci_cd_pipeline --> n_kubernetes_cluster
  classDef t1 fill:#12301f,stroke:#35d487,color:#e8eef6
  classDef t2 fill:#33270b,stroke:#f6bd3b,color:#e8eef6
  classDef t3 fill:#1d2a3d,stroke:#8c9bb0,color:#e8eef6
  classDef bz fill:#0f2540,stroke:#5fb0ff,color:#e8eef6
  class n_checkout_api,n_payments_gateway,n_auth_service,n_primary_database,n_web_storefront,n_mobile_backend,n_dns,n_load_balancers,n_cdn t1
  class n_search,n_message_queue,n_kubernetes_cluster,n_data_pipeline,n_cache_layer,n_vpn_gateway,n_siem t2
  class n_endpoint_protection,n_ci_cd_pipeline t3
  class b_online_checkout,b_customer_sign_in_and_accounts,b_product_search_and_discovery,b_security_monitoring,b_release_and_delivery bz
```

## Services

| Service | Group | Tier | Owner | SLO | Depends on |
|---|---|---|---|---|---|
| Checkout API | Customer Experience | 1 | Digital Commerce Engineering | 99.95% | Payments Gateway, Primary Database, Cache Layer, Auth Service |
| Payments Gateway | Platform | 1 | Platform Engineering | 99.95% | Message Queue, Primary Database |
| Auth Service | Platform | 1 | Platform Engineering | 99.95% | Primary Database, Cache Layer |
| Primary Database | Data | 1 | Data Platform | 99.95% | - |
| Web Storefront | Customer Experience | 1 | Digital Commerce Engineering | 99.95% | Search, CDN, Checkout API, Load Balancers |
| Mobile Backend | Customer Experience | 1 | Digital Commerce Engineering | 99.95% | Auth Service, Checkout API, Load Balancers |
| DNS | Network & Edge | 1 | Network Engineering | 99.95% | - |
| Load Balancers | Network & Edge | 1 | Network Engineering | 99.95% | DNS |
| CDN | Network & Edge | 1 | Network Engineering | 99.95% | DNS |
| Search | Customer Experience | 2 | Digital Commerce Engineering | 99.9% | Primary Database, Data Pipeline |
| Message Queue | Platform | 2 | Platform Engineering | 99.9% | Kubernetes Cluster |
| Kubernetes Cluster | Platform | 2 | Platform Engineering | 99.9% | DNS |
| Data Pipeline | Data | 2 | Data Platform | 99.9% | Message Queue, Primary Database |
| Cache Layer | Data | 2 | Data Platform | 99.9% | Kubernetes Cluster |
| VPN Gateway | Network & Edge | 2 | Network Engineering | 99.9% | DNS |
| SIEM | Security & Ops | 2 | Security Operations | 99.9% | Message Queue |
| Endpoint Protection | Security & Ops | 3 | Security Operations | 99.5% | SIEM |
| CI/CD Pipeline | Security & Ops | 3 | Release Engineering | 99.5% | Kubernetes Cluster |

Tier drives the objective, the alert urgency model and the acknowledgement timeout: tier 1 and 2 page on severity around the clock, tier 3 is business hours.

## Business services

| Business service | What customers get | Built on |
|---|---|---|
| Online Checkout | Customers can find products, pay and receive an order confirmation. | Web Storefront, Checkout API, Payments Gateway, Auth Service |
| Customer Sign-in and Accounts | Customers can sign in and manage their account on web and mobile. | Auth Service, Mobile Backend, Cache Layer |
| Product Search and Discovery | Customers can search and browse the catalog quickly. | Search, Data Pipeline, CDN |
| Security Monitoring | Security events are collected, correlated and endpoints are protected. | SIEM, Endpoint Protection, VPN Gateway |
| Release and Delivery | Engineering can build, test and ship changes safely. | CI/CD Pipeline, Kubernetes Cluster |

### Group business services

One roll-up per group, linked straight to the group's services. A status page maps to these.

| Group business service | Built on |
|---|---|
| Customer Experience | Checkout API, Web Storefront, Search, Mobile Backend |
| Platform | Auth Service, Payments Gateway, Message Queue, Kubernetes Cluster |
| Data | Primary Database, Data Pipeline, Cache Layer |
| Network and Edge | CDN, Load Balancers, DNS, VPN Gateway |
| Security and Ops | SIEM, Endpoint Protection, CI/CD Pipeline |

## Blast radius

If a service fails, everything that depends on it, directly or through other services, is impacted. Sorted by how far the failure spreads.

| Failing service | Impacted services | Business services at risk |
|---|---|---|
| DNS | Auth Service, CDN, CI/CD Pipeline, Cache Layer, Checkout API, Data Pipeline, Endpoint Protection, Kubernetes Cluster, Load Balancers, Message Queue, Mobile Backend, Payments Gateway, SIEM, Search, VPN Gateway, Web Storefront | Online Checkout, Customer Sign-in and Accounts, Product Search and Discovery, Security Monitoring, Release and Delivery |
| Kubernetes Cluster | Auth Service, CI/CD Pipeline, Cache Layer, Checkout API, Data Pipeline, Endpoint Protection, Message Queue, Mobile Backend, Payments Gateway, SIEM, Search, Web Storefront | Online Checkout, Customer Sign-in and Accounts, Product Search and Discovery, Security Monitoring, Release and Delivery |
| Message Queue | Checkout API, Data Pipeline, Endpoint Protection, Mobile Backend, Payments Gateway, SIEM, Search, Web Storefront | Online Checkout, Customer Sign-in and Accounts, Product Search and Discovery, Security Monitoring |
| Primary Database | Auth Service, Checkout API, Data Pipeline, Mobile Backend, Payments Gateway, Search, Web Storefront | Online Checkout, Customer Sign-in and Accounts, Product Search and Discovery |
| Cache Layer | Auth Service, Checkout API, Mobile Backend, Web Storefront | Online Checkout, Customer Sign-in and Accounts |
| Auth Service | Checkout API, Mobile Backend, Web Storefront | Online Checkout, Customer Sign-in and Accounts |
| Payments Gateway | Checkout API, Mobile Backend, Web Storefront | Online Checkout, Customer Sign-in and Accounts |
| Checkout API | Mobile Backend, Web Storefront | Online Checkout, Customer Sign-in and Accounts |
| Data Pipeline | Search, Web Storefront | Online Checkout, Product Search and Discovery |
| Load Balancers | Mobile Backend, Web Storefront | Online Checkout, Customer Sign-in and Accounts |
| CDN | Web Storefront | Online Checkout, Product Search and Discovery |
| SIEM | Endpoint Protection | Security Monitoring |
| Search | Web Storefront | Online Checkout, Product Search and Discovery |
| CI/CD Pipeline | - | Release and Delivery |
| Endpoint Protection | - | Security Monitoring |
| Mobile Backend | - | Customer Sign-in and Accounts |
| VPN Gateway | - | Security Monitoring |
| Web Storefront | - | Online Checkout |

## Files

- `topology.mmd`: the Mermaid source of the diagram.
- `topology.json`: the same topology as data (services, tiers, owners, dependencies, business services, group roll-ups).
- `topology.py` is the single source of truth (pure data). Edit it, then run `python3 export_topology.py .` to regenerate everything above.
- `export_topology.py` is the generator (standard library only).
