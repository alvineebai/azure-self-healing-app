# Azure Self-Healing Application

## 1. Business Problem Statement

The organization operates a customer-facing banking application that provides customers with access to essential financial services. The application currently faces availability and reliability challenges due to its dependency on a single application instance. When the instance experiences a failure, customers may lose access to banking services until manual intervention restores the application.

These disruptions negatively impact customer experience, interrupt business operations, increase operational overhead, and create potential financial and reputational risks for the organization.

To address these challenges, the organization seeks to implement a highly available, resilient, and self-healing application infrastructure within Microsoft Azure. The proposed solution must automatically detect unhealthy application instances, support automated recovery, distribute customer traffic across healthy replicas, and dynamically scale application capacity based on demand.

The objective is to minimize service disruptions, reduce dependency on manual intervention, improve operational visibility, and establish a reliable cloud infrastructure capable of supporting business continuity.

## 2. Functional Requirements

FR-001: The application must provide a health-check endpoint.

FR-002: The system must detect unhealthy application instances.

FR-003: The platform must automatically replace failed instances.

## 3. Non-Functional Requirements

NFR-001: The application must maintain a minimum of two replicas.

NFR-002: The application must support scaling up to five replicas.

NFR-003: All external application traffic must use HTTPS.
NFR-004 — Observability: The platform must collect application logs and metrics to support monitoring and troubleshooting.

NFR-005 — Recovery: The application must target recovery within 15 minutes following a single application-instance failure.