# misp-galaxy

![misp galaxy logo](https://raw.githubusercontent.com/MISP/misp-galaxy/refs/heads/main/doc/images/misp-galaxy-logo.png)
![Python application](https://github.com/MISP/misp-galaxy/workflows/Python%20application/badge.svg)

![MISP Pivot Explorer graph linking APT29 to Midnight Blizzard, MITRE ATT&CK group G0016 and the tools SNOWYAMBER, HALFRIG and QUARTERRIG](doc/images/apt29-pivot-explorer.png)

*In [MISP 3.0.1](https://github.com/MISP/MISP/releases/tag/v3.0.1), Pivot Explorer shows how the APT29 threat actor cluster relates to other actor records and tools.*

MISP galaxy is a simple method to express a large object called cluster that can be attached to MISP events or
attributes. A cluster can be composed of one or more elements. Elements are expressed as key-values. There
are default knowledge base (such as Threat Actors, Tools, Ransomware, ATT&CK matrixes) available in MISP galaxy
but those can be overwritten, replaced, updated, forked and shared as you wish.

Existing clusters and vocabularies can be used as-is or as a common knowledge base. MISP distribution can be applied
to each cluster to permit a limited or broader distribution scheme.

Galaxies can be also used to expressed existing matrix-like standards such as MITRE ATT&CK(tm) or custom ones.

The objective is to have a comment set of clusters for organizations starting analysis but that can be expanded
to localized information (which is not shared) or additional information (that can be shared).

## Galaxy clusters in MISP

The **Context** panel of this sample SolarWinds event groups seven clusters by attribution and behaviour.

![Event context showing APT29, the SolarWinds campaign, SUNBURST, TEARDROP and three MITRE ATT&CK techniques](doc/images/solarwinds-event-context.png)

Open the APT29 cluster’s **Matrix** tab to compare techniques observed in events with those declared in cluster relationships.

![MITRE ATT&CK Enterprise matrix with declared techniques for APT29 and similar clusters highlighted by tactic](doc/images/apt29-attack-matrix.png)

## Explore relationships online

Search the [MISP Galaxy relationship graph](https://misp-galaxy.org/graph/) by cluster name or UUID.
In the [APT29 example](https://misp-galaxy.org/graph/?galaxy=threat-actor&cluster=APT29), select **SNOWYAMBER**
and choose **View relationships** to see how the tool connects to both APT29 and UNC2452.

![MISP Galaxy website showing APT29 linked to three tools, Midnight Blizzard, UNC2452 and MITRE ATT&CK group G0016](doc/images/apt29-website-graph.png)

# Available Galaxy - clusters

## 360.net Threat Actors

[360.net Threat Actors](https://www.misp-galaxy.org/360net) - Known or estimated adversary groups as identified by 360.net.

Category: *actor* - source: *https://apt.360.net/aptlist* - total: *42* elements

[[HTML](https://www.misp-galaxy.org/360net)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/360net.json)]

## Agent Threat Rules

[Agent Threat Rules](https://www.misp-galaxy.org/agent-threat-rules) - Open detection rules for AI agent threats — prompt injection, tool poisoning, MCP server attacks, skill compromise. Each cluster value is one ATR rule with category, severity, and CVE/OWASP/MITRE ATLAS references where mapped.

Category: *agent-threat-rules* - source: *https://github.com/Agent-Threat-Rule/agent-threat-rules* - total: *844* elements

[[HTML](https://www.misp-galaxy.org/agent-threat-rules)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/agent-threat-rules.json)]

## AI Model

[AI Model](https://www.misp-galaxy.org/ai-model) - AI models and model families identified in incident evidence, independent of the inference provider.

Category: *tool* - source: *MISP Project and public model catalogs* - total: *20* elements

[[HTML](https://www.misp-galaxy.org/ai-model)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/ai-model.json)]

## Ammunitions

[Ammunitions](https://www.misp-galaxy.org/ammunitions) - Common ammunitions galaxy

Category: *firearm* - source: *https://ammo.com/* - total: *409* elements

[[HTML](https://www.misp-galaxy.org/ammunitions)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/ammunitions.json)]

## Android

[Android](https://www.misp-galaxy.org/android) - Android malware galaxy based on multiple open sources.

Category: *tool* - source: *Open Sources* - total: *490* elements

[[HTML](https://www.misp-galaxy.org/android)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/android.json)]

## Agentic Offensive Framework (AOF)

[Agentic Offensive Framework (AOF)](https://www.misp-galaxy.org/aof) - Frameworks and related AI agents identified in security assessments, research and incident reports. A tag identifies software and does not establish malicious use.

Category: *tool* - source: *MISP Project, offensive.agency with data by ONYPHE (CC BY 4.0), D4 Project Plum Antibodies, Google Threat Intelligence Group, research papers and vendor publications* - total: *142* elements

[[HTML](https://www.misp-galaxy.org/aof)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/aof.json)]

## Azure Threat Research Matrix

[Azure Threat Research Matrix](https://www.misp-galaxy.org/atrm) - The purpose of the Azure Threat Research Matrix (ATRM) is to educate readers on the potential of Azure-based tactics, techniques, and procedures (TTPs). It is not to teach how to weaponize or specifically abuse them. For this reason, some specific commands will be obfuscated or parts will be omitted to prevent abuse.

Category: *atrm* - source: *https://github.com/microsoft/Azure-Threat-Research-Matrix* - total: *90* elements

[[HTML](https://www.misp-galaxy.org/atrm)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/atrm.json)]

## attck4fraud

[attck4fraud](https://www.misp-galaxy.org/attck4fraud) - attck4fraud - Principles of MITRE ATT&CK in the fraud domain

Category: *guidelines* - source: *Open Sources* - total: *71* elements

[[HTML](https://www.misp-galaxy.org/attck4fraud)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/attck4fraud.json)]

## Backdoor

[Backdoor](https://www.misp-galaxy.org/backdoor) - A list of backdoor malware.

Category: *tool* - source: *Open Sources* - total: *117* elements

[[HTML](https://www.misp-galaxy.org/backdoor)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/backdoor.json)]

## Banker

[Banker](https://www.misp-galaxy.org/banker) - A list of banker malware.

Category: *tool* - source: *Open Sources* - total: *53* elements

[[HTML](https://www.misp-galaxy.org/banker)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/banker.json)]

## Bhadra Framework

[Bhadra Framework](https://www.misp-galaxy.org/bhadra-framework) - Bhadra Threat Modeling Framework

Category: *mobile* - source: *https://arxiv.org/pdf/2005.05110.pdf* - total: *47* elements

[[HTML](https://www.misp-galaxy.org/bhadra-framework)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/bhadra-framework.json)]

## Busy is the New Stupid framework

[Busy is the New Stupid framework](https://www.misp-galaxy.org/bitns) - Busy is the New Stupid framework - A tactical framework, examining how busyness compromises cognitive function, strategic thinking, and effectiveness. Created by Ross Young.

Category: *user-tie* - source: *https://www.cisotradecraft.com/bitns* - total: *40* elements

[[HTML](https://www.misp-galaxy.org/bitns)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/bitns.json)]

## Botnet

[Botnet](https://www.misp-galaxy.org/botnet) - Botnet galaxy.

Category: *tool* - source: *MISP Project* - total: *173* elements

[[HTML](https://www.misp-galaxy.org/botnet)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/botnet.json)]

## Branded Vulnerability

[Branded Vulnerability](https://www.misp-galaxy.org/branded_vulnerability) - List of known vulnerabilities and attacks with a branding

Category: *vulnerability* - source: *Open Sources* - total: *636* elements

[[HTML](https://www.misp-galaxy.org/branded_vulnerability)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/branded_vulnerability.json)]

## Cert EU GovSector

[Cert EU GovSector](https://www.misp-galaxy.org/cert-eu-govsector) - Cert EU GovSector

Category: *sector* - source: *CERT-EU* - total: *6* elements

[[HTML](https://www.misp-galaxy.org/cert-eu-govsector)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cert-eu-govsector.json)]

## China Defence Universities Tracker

[China Defence Universities Tracker](https://www.misp-galaxy.org/china-defence-universities) - The China Defence Universities Tracker is a database of Chinese institutions engaged in military or security-related science and technology research. It was created by ASPI’s International Cyber Policy Centre.

Category: *academic-institution* - source: *ASPI International Cyber Policy Centre* - total: *159* elements

[[HTML](https://www.misp-galaxy.org/china-defence-universities)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/china-defence-universities.json)]

## Concealment Layers for Online Anonymity and Knowledge (CLOAK)

[Concealment Layers for Online Anonymity and Knowledge (CLOAK)](https://www.misp-galaxy.org/cloak) - Concealment Layers for Online Anonymity and Knowledge (CLOAK) is a knowledge base of cybercriminal concealment measures inspired by MITRE ATT&CK. This matrix-like galaxy organises concealment practices across technical, behavioural, and physical layers to support investigation, common referencing, gap analysis, and defensive planning. The source project describes CLOAK as derived from qualitative research over more than 200 OpSec guides and its initial public version as containing 13 tactics, 109 techniques, 679 sub-techniques, and 586 procedures.

Category: *concealment* - source: *https://github.com/Mickinthemiddle/CLOAK* - total: *13* elements

[[HTML](https://www.misp-galaxy.org/cloak)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cloak.json)]

## CONCORDIA Mobile Modelling Framework - Attack Pattern

[CONCORDIA Mobile Modelling Framework - Attack Pattern](https://www.misp-galaxy.org/cmtmf-attack-pattern) - A list of Techniques in CONCORDIA Mobile Modelling Framework.

Category: *cmtmf-attack-pattern* - source: *https://5g4iot.vlab.cs.hioa.no/* - total: *93* elements

[[HTML](https://www.misp-galaxy.org/cmtmf-attack-pattern)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cmtmf-attack-pattern.json)]

## Country

[Country](https://www.misp-galaxy.org/country) - Country meta information based on the database provided by geonames.org.

Category: *country* - source: *MISP Project* - total: *252* elements

[[HTML](https://www.misp-galaxy.org/country)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/country.json)]

## Cryptominers

[Cryptominers](https://www.misp-galaxy.org/cryptominers) - A list of cryptominer and cryptojacker malware.

Category: *Cryptominers* - source: *Open Source Intelligence* - total: *5* elements

[[HTML](https://www.misp-galaxy.org/cryptominers)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cryptominers.json)]

## CTI-CMM 1.3

[CTI-CMM 1.3](https://www.misp-galaxy.org/cti-cmm-1-3) - Cyber Threat Intelligence Capability Maturity Model (CTI-CMM) version 1.3 maturity-indicator practices represented as a matrix-like galaxy by stakeholder domain.

Category: *cyber-threat-intelligence-maturity-model* - source: *https://github.com/cti-cmm/framework* - total: *199* elements

[[HTML](https://www.misp-galaxy.org/cti-cmm-1-3)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cti-cmm-1-3.json)]

## CyberFundamentals 2023 Assurance Requirements

[CyberFundamentals 2023 Assurance Requirements](https://www.misp-galaxy.org/cyfun-assurance-requirements-2023) - CyberFundamentals 2023 assurance-level control matrix for MISP. Each cluster value is a level-specific control instance with provenance and key-measure metadata; normative text is referenced, not embedded.

Category: *cybersecurity-framework* - source: *https://atwork.safeonweb.be/tools-resources/cyberfundamentals-framework* - total: *233* elements

[[HTML](https://www.misp-galaxy.org/cyfun-assurance-requirements-2023)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cyfun-assurance-requirements-2023.json)]

## CyberFundamentals 2023 Control Catalogue

[CyberFundamentals 2023 Control Catalogue](https://www.misp-galaxy.org/cyfun-control-catalogue-2023) - Normalized CyberFundamentals 2023 control catalogue. Values preserve identifiers, assurance-level availability, official provenance, and key-measure mapping without reproducing normative text.

Category: *cybersecurity-framework* - source: *https://atwork.safeonweb.be/tools-resources/cyberfundamentals-framework* - total: *107* elements

[[HTML](https://www.misp-galaxy.org/cyfun-control-catalogue-2023)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/cyfun-control-catalogue-2023.json)]

## DeTT&CT Data Sources

[DeTT&CT Data Sources](https://www.misp-galaxy.org/dettect-data-source) - Log sources that DeTT&CT maps to MITRE ATT&CK techniques and sub-techniques for detection and threat hunting.

Category: *data-source* - source: *https://github.com/rabobank-cdc/DeTTECT* - total: *4* elements

[[HTML](https://www.misp-galaxy.org/dettect-data-source)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/dettect-data-source.json)]

## DIMA Techniques

[DIMA Techniques](https://www.misp-galaxy.org/dima-techniques) - DIMA is a social engineering and cognitive manipulation framework organized by phase, tactic, and technique.

Category: *dima* - source: *https://github.com/M82-project/DIMA* - total: *44* elements

[[HTML](https://www.misp-galaxy.org/dima-techniques)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/dima-techniques.json)]

## Actor Types

[Actor Types](https://www.misp-galaxy.org/disarm-actortypes) - DISARM is a framework designed for describing and understanding disinformation incidents.

Category: *disarm* - source: *https://github.com/DISARMFoundation/DISARMframeworks* - total: *33* elements

[[HTML](https://www.misp-galaxy.org/disarm-actortypes)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/disarm-actortypes.json)]

## Countermeasures

[Countermeasures](https://www.misp-galaxy.org/disarm-countermeasures) - DISARM is a framework designed for describing and understanding disinformation incidents.

Category: *disarm* - source: *https://github.com/DISARMFoundation/DISARMframeworks* - total: *139* elements

[[HTML](https://www.misp-galaxy.org/disarm-countermeasures)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/disarm-countermeasures.json)]

## Detections

[Detections](https://www.misp-galaxy.org/disarm-detections) - DISARM is a framework designed for describing and understanding disinformation incidents.

Category: *disarm* - source: *https://github.com/DISARMFoundation/DISARMframeworks* - total: *94* elements

[[HTML](https://www.misp-galaxy.org/disarm-detections)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/disarm-detections.json)]

## Techniques

[Techniques](https://www.misp-galaxy.org/disarm-techniques) - DISARM is a framework designed for describing and understanding disinformation incidents.

Category: *disarm* - source: *https://github.com/DISARMFoundation/DISARMframeworks* - total: *298* elements

[[HTML](https://www.misp-galaxy.org/disarm-techniques)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/disarm-techniques.json)]

## Election guidelines

[Election guidelines](https://www.misp-galaxy.org/election-guidelines) - Universal Development and Security Guidelines as Applicable to Election Technology.

Category: *guidelines* - source: *Open Sources* - total: *23* elements

[[HTML](https://www.misp-galaxy.org/election-guidelines)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/election-guidelines.json)]

## Entity

[Entity](https://www.misp-galaxy.org/entity) - Description of entities that can be involved in events.

Category: *actor* - source: *MISP Project* - total: *4* elements

[[HTML](https://www.misp-galaxy.org/entity)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/entity.json)]

## Synthetic Exercise World

[Synthetic Exercise World](https://www.misp-galaxy.org/exercise-world) - Self-contained fictional world dataset for cyber exercises and standards documents.

Category: *tool* - source: *https://www.misp-project.org/galaxy.html* - total: *60* elements

[[HTML](https://www.misp-galaxy.org/exercise-world)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/exercise-world.json)]

## Exploit-Kit

[Exploit-Kit](https://www.misp-galaxy.org/exploit-kit) - Exploit-Kit is an enumeration of some exploitation kits used by adversaries. The list includes document, browser and router exploit kits.It's not meant to be totally exhaustive but aim at covering the most seen in the past 5 years

Category: *tool* - source: *MISP Project* - total: *54* elements

[[HTML](https://www.misp-galaxy.org/exploit-kit)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/exploit-kit.json)]

## Information Manipulation Sets

[Information Manipulation Sets](https://www.misp-galaxy.org/fimi-ims) - Information Manipulation Sets (IMS) group behaviours and resources provisionally associated with a common operator. The operator may be unknown. A match alone establishes neither responsibility for an incident nor state control.

Category: *disinformation* - source: *EEAS, 4th FIMI Threat Report (2026), US Special Counsel, Report on Russian Interference (2019), and VIGINUM, Rokh Solis (2026). See individual references.* - total: *8* elements

[[HTML](https://www.misp-galaxy.org/fimi-ims)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/fimi-ims.json)]

## Firearms

[Firearms](https://www.misp-galaxy.org/firearms) - Common firearms galaxy

Category: *firearm* - source: *https://www.impactguns.com* - total: *5953* elements

[[HTML](https://www.misp-galaxy.org/firearms)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/firearms.json)]

## FireHOL IPsets

[FireHOL IPsets](https://www.misp-galaxy.org/firehol-ipsets) - FireHOL IPsets Knowlege Base

Category: *IPset* - source: *https://iplists.firehol.org/* - total: *194* elements

[[HTML](https://www.misp-galaxy.org/firehol-ipsets)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/firehol-ipsets.json)]

## FIRST CSIRT Services Framework

[FIRST CSIRT Services Framework](https://www.misp-galaxy.org/first-csirt-services-framework) - The Computer Security Incident Response Team (CSIRT) Services Framework is a high-level document describing in a structured way a collection of cyber security services and associated functions that Computer Security Incident Response Teams and other teams providing incident management related services may provide

Category: *csirt* - source: *https://www.first.org/standards/frameworks/csirts/csirt_services_framework_v2.1* - total: *97* elements

[[HTML](https://www.misp-galaxy.org/first-csirt-services-framework)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/first-csirt-services-framework.json)]

## FIRST DNS Abuse Techniques Matrix

[FIRST DNS Abuse Techniques Matrix](https://www.misp-galaxy.org/first-dns) - The Domain Name System (DNS) is a critical part of the Internet, including mapping domain names to IP addresses. Malicious threat actors use domain names, their corresponding technical resources, and other parts of the DNS infrastructure, including its protocols, for their malicious cyber operations. CERTs are confronted with reported DNS abuse on a continuous basis, and rely heavily on DNS analysis and infrastructure to protect their constituencies. Understanding the international customary norms applicable for detecting and mitigating DNS abuse from the perspective of the global incident response community is critical for the open Internet’s stability, security and resiliency. See also https://www.first.org/global/sigs/dns/ for more information.

Category: *first-dns* - source: *https://www.first.org/global/sigs/dns/* - total: *21* elements

[[HTML](https://www.misp-galaxy.org/first-dns)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/first-dns.json)]

## GSMA MoTIF

[GSMA MoTIF](https://www.misp-galaxy.org/gsma-motif) - Mobile Threat Intelligence Framework (MoTIF) Principles. 

Category: *attack-pattern* - source: *https://www.gsma.com/solutions-and-impact/technologies/security/latest-news/establishing-motif-the-mobile-threat-intelligence-framework/* - total: *50* elements

[[HTML](https://www.misp-galaxy.org/gsma-motif)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/gsma-motif.json)]

## Human Layer Kill Chain

[Human Layer Kill Chain](https://www.misp-galaxy.org/human-kill-chain) - Human Layer Kill Chain (HKC) framework

Category: *humint* - source: *https://arxiv.org/pdf/2505.24685* - total: *17* elements

[[HTML](https://www.misp-galaxy.org/human-kill-chain)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/human-kill-chain.json)]

## Inference Provider

[Inference Provider](https://www.misp-galaxy.org/inference-provider) - Inference APIs, model routers and hosting platforms identified in incident evidence, independent of the model used.

Category: *service* - source: *MISP Project and public model catalogs* - total: *10* elements

[[HTML](https://www.misp-galaxy.org/inference-provider)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/inference-provider.json)]

## Intelligence Agencies

[Intelligence Agencies](https://www.misp-galaxy.org/intelligence-agencies) - List of intelligence agencies

Category: *Intelligence Agencies* - source: *https://en.wikipedia.org/wiki/List_of_intelligence_agencies* - total: *436* elements

[[HTML](https://www.misp-galaxy.org/intelligence-agencies)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/intelligence-agencies.json)]

## INTERPOL DWVA Taxonomy

[INTERPOL DWVA Taxonomy](https://www.misp-galaxy.org/interpol-dwva) - This taxonomy defines common forms of abuses and entities that represent real-world actors and service that are part of a larger Darknet- and Cryptoasset Ecosystems.

Category: *dwva* - source: *https://interpol-innovation-centre.github.io/DW-VA-Taxonomy/* - total: *94* elements

[[HTML](https://www.misp-galaxy.org/interpol-dwva)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/interpol-dwva.json)]

## iOS

[iOS](https://www.misp-galaxy.org/ios) - Malware targeting Apple iOS, including spyware, banking trojans and information stealers documented in public research.

Category: *tool* - source: *Open Sources* - total: *22* elements

[[HTML](https://www.misp-galaxy.org/ios)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/ios.json)]

## IT Infrastructure Equipment

[IT Infrastructure Equipment](https://www.misp-galaxy.org/it-infrastructure-equipment) - Generic types of IT infrastructure equipment used in enterprise environments, including network, security, server, and client equipment.

Category: *it-infrastructure-equipment* - source: *MISP Project* - total: *28* elements

[[HTML](https://www.misp-galaxy.org/it-infrastructure-equipment)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/it-infrastructure-equipment.json)]

## Malpedia

[Malpedia](https://www.misp-galaxy.org/malpedia) - Malware galaxy cluster based on Malpedia.

Category: *tool* - source: *Malpedia* - total: *3683* elements

[[HTML](https://www.misp-galaxy.org/malpedia)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/malpedia.json)]

## Microsoft Activity Group actor

[Microsoft Activity Group actor](https://www.misp-galaxy.org/microsoft-activity-group) - Activity groups as described by Microsoft

Category: *actor* - source: *MISP Project* - total: *179* elements

[[HTML](https://www.misp-galaxy.org/microsoft-activity-group)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/microsoft-activity-group.json)]

## Misinformation Pattern

[Misinformation Pattern](https://www.misp-galaxy.org/misinfosec-amitt-misinformation-pattern) - AM!TT Technique

Category: *misinformation-pattern* - source: *https://github.com/misinfosecproject/amitt_framework* - total: *61* elements

[[HTML](https://www.misp-galaxy.org/misinfosec-amitt-misinformation-pattern)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/misinfosec-amitt-misinformation-pattern.json)]

## MITRE ATT&CK Analytics

[MITRE ATT&CK Analytics](https://www.misp-galaxy.org/mitre-analytic) - Detection analytics from MITRE ATT&CK.

Category: *attack-pattern* - source: *https://attack.mitre.org/analytics/* - total: *2283* elements

[[HTML](https://www.misp-galaxy.org/mitre-analytic)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-analytic.json)]

## MITRE ATT&CK Assets

[MITRE ATT&CK Assets](https://www.misp-galaxy.org/mitre-asset) - Assets from MITRE ATT&CK, representing the devices and systems that adversaries target.

Category: *asset* - source: *https://github.com/mitre/cti* - total: *18* elements

[[HTML](https://www.misp-galaxy.org/mitre-asset)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-asset.json)]

## MITRE ATLAS Techniques

[MITRE ATLAS Techniques](https://www.misp-galaxy.org/mitre-atlas-attack-pattern) - Techniques from MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems).

Category: *attack-pattern* - source: *https://github.com/mitre-atlas/atlas-data* - total: *240* elements

[[HTML](https://www.misp-galaxy.org/mitre-atlas-attack-pattern)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-atlas-attack-pattern.json)]

## MITRE ATLAS Case Studies

[MITRE ATLAS Case Studies](https://www.misp-galaxy.org/mitre-atlas-case-study) - Case studies from MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems): real-world incidents and red team exercises against AI systems.

Category: *actor* - source: *https://github.com/mitre-atlas/atlas-data* - total: *85* elements

[[HTML](https://www.misp-galaxy.org/mitre-atlas-case-study)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-atlas-case-study.json)]

## MITRE ATLAS Mitigations

[MITRE ATLAS Mitigations](https://www.misp-galaxy.org/mitre-atlas-course-of-action) - Mitigations from MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems).

Category: *course-of-action* - source: *https://github.com/mitre-atlas/atlas-data* - total: *44* elements

[[HTML](https://www.misp-galaxy.org/mitre-atlas-course-of-action)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-atlas-course-of-action.json)]

## MITRE ATT&CK Techniques

[MITRE ATT&CK Techniques](https://www.misp-galaxy.org/mitre-attack-pattern) - Techniques, sub-techniques and tactics from MITRE ATT&CK (Enterprise, Mobile, PRE and ICS).

Category: *attack-pattern* - source: *https://github.com/mitre/cti* - total: *1414* elements

[[HTML](https://www.misp-galaxy.org/mitre-attack-pattern)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-attack-pattern.json)]

## MITRE ATT&CK Campaigns

[MITRE ATT&CK Campaigns](https://www.misp-galaxy.org/mitre-campaign) - Campaigns tracked by MITRE ATT&CK.

Category: *actor* - source: *https://github.com/mitre/cti* - total: *62* elements

[[HTML](https://www.misp-galaxy.org/mitre-campaign)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-campaign.json)]

## MITRE ATT&CK Mitigations

[MITRE ATT&CK Mitigations](https://www.misp-galaxy.org/mitre-course-of-action) - Mitigations from MITRE ATT&CK.

Category: *course-of-action* - source: *https://github.com/mitre/cti* - total: *335* elements

[[HTML](https://www.misp-galaxy.org/mitre-course-of-action)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-course-of-action.json)]

## MITRE D3FEND Techniques

[MITRE D3FEND Techniques](https://www.misp-galaxy.org/mitre-d3fend) - Defensive countermeasure techniques from MITRE D3FEND.

Category: *d3fend* - source: *https://d3fend.mitre.org/* - total: *275* elements

[[HTML](https://www.misp-galaxy.org/mitre-d3fend)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-d3fend.json)]

## MITRE ATT&CK Data Components

[MITRE ATT&CK Data Components](https://www.misp-galaxy.org/mitre-data-component) - Data components from MITRE ATT&CK, refining data sources into the specific properties relevant to detection.

Category: *data-component* - source: *https://github.com/mitre/cti* - total: *123* elements

[[HTML](https://www.misp-galaxy.org/mitre-data-component)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-data-component.json)]

## MITRE ATT&CK Data Sources

[MITRE ATT&CK Data Sources](https://www.misp-galaxy.org/mitre-data-source) - Data sources from MITRE ATT&CK, representing the information that can be collected by sensors and logs.

Category: *data-source* - source: *https://github.com/mitre/cti* - total: *42* elements

[[HTML](https://www.misp-galaxy.org/mitre-data-source)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-data-source.json)]

## MITRE ATT&CK Detection Strategies

[MITRE ATT&CK Detection Strategies](https://www.misp-galaxy.org/mitre-detection-strategy) - Detection strategies from MITRE ATT&CK.

Category: *attack-pattern* - source: *https://attack.mitre.org/detectionstrategies/* - total: *935* elements

[[HTML](https://www.misp-galaxy.org/mitre-detection-strategy)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-detection-strategy.json)]

## MITRE Engage

[MITRE Engage](https://www.misp-galaxy.org/mitre-engage-framework) - Activities, approaches, goals and vulnerabilities from the MITRE Engage framework.

Category: *engage* - source: *https://engage.mitre.org* - total: *77* elements

[[HTML](https://www.misp-galaxy.org/mitre-engage-framework)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-engage-framework.json)]

## MITRE Fight Fraud Framework Techniques

[MITRE Fight Fraud Framework Techniques](https://www.misp-galaxy.org/mitre-fraud-framework) - Fraud techniques from the MITRE Fight Fraud Framework (F3).

Category: *attack-pattern* - source: *https://ctid.mitre.org/fightfraud* - total: *123* elements

[[HTML](https://www.misp-galaxy.org/mitre-fraud-framework)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-fraud-framework.json)]

## MITRE ATT&CK Groups

[MITRE ATT&CK Groups](https://www.misp-galaxy.org/mitre-intrusion-set) - Adversary groups tracked by MITRE ATT&CK.

Category: *actor* - source: *https://github.com/mitre/cti* - total: *197* elements

[[HTML](https://www.misp-galaxy.org/mitre-intrusion-set)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-intrusion-set.json)]

## MITRE ATT&CK Software

[MITRE ATT&CK Software](https://www.misp-galaxy.org/mitre-software) - Malware and legitimate tools used by adversaries, tracked by MITRE ATT&CK.

Category: *tool* - source: *https://github.com/mitre/cti* - total: *982* elements

[[HTML](https://www.misp-galaxy.org/mitre-software)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/mitre-software.json)]

## NACE

[NACE](https://www.misp-galaxy.org/nace) - version 2.1 - The Statistical Classification of Economic Activities in the European Community, commonly referred to as NACE (for the French term "nomenclature statistique des activités économiques dans la Communauté européenne"), is the industry standard classification system used in the European Union.

Category: *sector* - source: *https://ec.europa.eu/eurostat/web/metadata/classifications* - total: *1047* elements

[[HTML](https://www.misp-galaxy.org/nace)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nace.json)]

## NAICS

[NAICS](https://www.misp-galaxy.org/naics) - The North American Industry Classification System or NAICS is a classification of business establishments by type of economic activity (the process of production).

Category: *sector* - source: *North American Industry Classification System - NAICS* - total: *2125* elements

[[HTML](https://www.misp-galaxy.org/naics)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/naics.json)]

## NATO

[NATO](https://www.misp-galaxy.org/nato) - The North Atlantic Treaty Organization, also called the North Atlantic Alliance, is an intergovernmental transnational military alliance of 32 member states—30 European and 2 North American. Established in the aftermath of World War II, the organization implements the North Atlantic Treaty, signed in Washington, D.C., on 4 April 1949. NATO is a collective security system: its independent member states agree to defend each other against attacks by third parties. 

Category: *actor* - source: *North Atlantic Treaty Organization - NATO* - total: *7* elements

[[HTML](https://www.misp-galaxy.org/nato)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nato.json)]

## NICE Competency areas

[NICE Competency areas](https://www.misp-galaxy.org/nice-framework-competency_areas) - Competency areas based on the NIST NICE framework

Category: *workforce* - source: *https://csrc.nist.gov/pubs/sp/800/181/r1/final* - total: *11* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-competency_areas)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-competency_areas.json)]

## NICE Knowledges

[NICE Knowledges](https://www.misp-galaxy.org/nice-framework-knowledges) - Knowledge based on the NIST NICE framework

Category: *workforce* - source: *https://csrc.nist.gov/pubs/sp/800/181/r1/final* - total: *640* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-knowledges)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-knowledges.json)]

## OPM codes in cybersecurity

[OPM codes in cybersecurity](https://www.misp-galaxy.org/nice-framework-opm_codes) - Office of Personnel Management codes in cybersecurity

Category: *workforce* - source: *https://dw.opm.gov/datastandards/referenceData/2273/current* - total: *52* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-opm_codes)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-opm_codes.json)]

## NICE Skills

[NICE Skills](https://www.misp-galaxy.org/nice-framework-skills) - Skills based on the NIST NICE framework

Category: *workforce* - source: *https://csrc.nist.gov/pubs/sp/800/181/r1/final* - total: *556* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-skills)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-skills.json)]

## NICE Tasks

[NICE Tasks](https://www.misp-galaxy.org/nice-framework-tasks) - Tasks based on the NIST NICE framework

Category: *workforce* - source: *https://csrc.nist.gov/pubs/sp/800/181/r1/final* - total: *1084* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-tasks)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-tasks.json)]

## NICE Work Roles

[NICE Work Roles](https://www.misp-galaxy.org/nice-framework-work_roles) - Work roles based on the NIST NICE framework

Category: *workforce* - source: *https://csrc.nist.gov/pubs/sp/800/181/r1/final* - total: *52* elements

[[HTML](https://www.misp-galaxy.org/nice-framework-work_roles)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/nice-framework-work_roles.json)]

## o365-exchange-techniques

[o365-exchange-techniques](https://www.misp-galaxy.org/o365-exchange-techniques) - o365-exchange-techniques - Office365/Exchange related techniques by @johnLaTwC and @inversecos

Category: *guidelines* - source: *Open Sources, https://www.inversecos.com/2021/09/office365-attacks-bypassing-mfa.html* - total: *62* elements

[[HTML](https://www.misp-galaxy.org/o365-exchange-techniques)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/o365-exchange-techniques.json)]

## online-service

[online-service](https://www.misp-galaxy.org/online-service) - Known public online services.

Category: *tool* - source: *Open Sources* - total: *1* elements

[[HTML](https://www.misp-galaxy.org/online-service)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/online-service.json)]

## Operating Systems

[Operating Systems](https://www.misp-galaxy.org/operating-system) - Operating systems galaxy including major desktop, server, mobile, embedded, and mainframe operating systems with platform metadata.

Category: *software* - source: *Open Sources* - total: *31* elements

[[HTML](https://www.misp-galaxy.org/operating-system)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/operating-system.json)]

## PLOT4ai

[PLOT4ai](https://www.misp-galaxy.org/plot4ai) - Practical Library Of Threats 4 Artificial Intelligence (PLOT4ai) risk cards for threat modeling responsible AI systems.

Category: *ai-threat-modeling* - source: *https://github.com/PLOT4ai/plot4ai-library/blob/main/deck.json* - total: *138* elements

[[HTML](https://www.misp-galaxy.org/plot4ai)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/plot4ai.json)]

## Preventive Measure

[Preventive Measure](https://www.misp-galaxy.org/preventive-measure) - Preventive measures based on the ransomware document overview as published in https://docs.google.com/spreadsheets/d/1TWS238xacAto-fLKh1n5uTsdijWdCEsGIM0Y0Hvmc5g/pubhtml# . The preventive measures are quite generic and can fit any standard Windows infrastructure and their security measures.

Category: *measure* - source: *MISP Project* - total: *23* elements

[[HTML](https://www.misp-galaxy.org/preventive-measure)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/preventive-measure.json)]

## Producer

[Producer](https://www.misp-galaxy.org/producer) - List of threat intelligence producer from security vendors to CERTs including any producer of intelligence at large.

Category: *actor* - source: *MISP Project* - total: *135* elements

[[HTML](https://www.misp-galaxy.org/producer)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/producer.json)]

## R3SPOND

[R3SPOND](https://www.misp-galaxy.org/r3spond) - R3SPOND is an incident response framework for coordinating technical and organizational measures from preparation through follow-up.

Category: *incident-response* - source: *https://sva-cybersecurity.github.io/R3SPOND/* - total: *111* elements

[[HTML](https://www.misp-galaxy.org/r3spond)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/r3spond.json)]

## Ransomware

[Ransomware](https://www.misp-galaxy.org/ransomware) - Ransomware galaxy based on different sources and maintained by the MISP Project.

Category: *tool* - source: *Various* - total: *2239* elements

[[HTML](https://www.misp-galaxy.org/ransomware)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/ransomware.json)]

## RAT

[RAT](https://www.misp-galaxy.org/rat) - remote administration tool or remote access tool (RAT), also called sometimes remote access trojan, is a piece of software or programming that allows a remote "operator" to control a system as if they have physical access to that system.

Category: *tool* - source: *MISP Project* - total: *274* elements

[[HTML](https://www.misp-galaxy.org/rat)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/rat.json)]

## Regions UN M49

[Regions UN M49](https://www.misp-galaxy.org/region) - Regions based on UN M49.

Category: *location* - source: *https://unstats.un.org/unsd/methodology/m49/overview/* - total: *32* elements

[[HTML](https://www.misp-galaxy.org/region)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/region.json)]

## RMM tools

[RMM tools](https://www.misp-galaxy.org/rmm-tool) - Remote monitoring and management tools listed by LOLRMM.

Category: *tool* - source: *https://lolrmm.io/* - total: *288* elements

[[HTML](https://www.misp-galaxy.org/rmm-tool)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/rmm-tool.json)]

## rsit

[rsit](https://www.misp-galaxy.org/rsit) - rsit

Category: *rsit* - source: *https://github.com/enisaeu/Reference-Security-Incident-Taxonomy-Task-Force* - total: *39* elements

[[HTML](https://www.misp-galaxy.org/rsit)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/rsit.json)]

## SCOR - About

[SCOR - About](https://www.misp-galaxy.org/scor-about) - Framing overview entries for the SCOR MISP Framing. One value per real galaxy (four reference, two informative) plus a top-level Framing overview and a contribution-process entry. Descriptor only; the six real galaxies carry the working vocabulary.

Category: *meta* - source: *Project documentation* - total: *8* elements

[[HTML](https://www.misp-galaxy.org/scor-about)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-about.json)]

## SCOR Attack Paths

[SCOR Attack Paths](https://www.misp-galaxy.org/scor-attack-paths) - Informative galaxy: known attack paths through converged platforms. Every value uses the TEN form AN-ATT-Attack Path; individual paths are distinguished by meta.display_name and uuid. Each path describes initial access, lateral movement, and intended target (meta.initial-access, meta.lateral-movement, meta.intended-target), and lists the TENs it typically exploits in meta.toe-candidates (TOE reference notes in full TEN form). Relationships to TENs (the actual TOE relationship), Detection Signatures, and Resilience Measures are created by analysts in MISP, not precalculated here.

Category: *attack-pattern* - source: *Open sources curated by the SCOR steward.* - total: *9* elements

[[HTML](https://www.misp-galaxy.org/scor-attack-paths)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-attack-paths.json)]

## SCOR Detection Signatures

[SCOR Detection Signatures](https://www.misp-galaxy.org/scor-detection-signatures) - Reference vocabulary for SCOR AN-DET values. Every value uses the TEN form AN-DET-Detection Signature; individual signatures are distinguished by meta.display_name and uuid. Each signature is expressed as a full RootA (roota.io) rule embedded in meta.roota and carries a mandatory METEORSTORM layer mapping (meta.pce, meta.seg, meta.svc, meta.ast), each a METEORSTORM TAG value or NA. TDM relationships to TEN clusters are created by analysts in MISP, not precalculated here.

Category: *scor* - source: *https://misp-galaxy.org/scor-detection-signatures/* - total: *2* elements

[[HTML](https://www.misp-galaxy.org/scor-detection-signatures)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-detection-signatures.json)]

## SCOR Exposure Domain

[SCOR Exposure Domain](https://www.misp-galaxy.org/scor-exposure-domain) - Reference vocabulary for the five exposure domains of the METEORSTORM threat model (METEORSTORM Quick Guide Table 2.2). Applied orthogonally to the SCOR layer schema (PCE/SEG/SVC/AST/AN): an analyst attaches an Exposure Domain alongside the layer tags to express attack mode without overloading the layer schema. Each value is stable; UUIDs are immutable.

Category: *exposure-domain* - source: *Project documentation* - total: *5* elements

[[HTML](https://www.misp-galaxy.org/scor-exposure-domain)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-exposure-domain.json)]

## SCOR Incidents

[SCOR Incidents](https://www.misp-galaxy.org/scor-incidents) - Informative galaxy: an authoritative reference to known space cybersecurity incidents relevant to converged platforms, each carrying a confidence score (meta.confidence, 1-10) and its basis (meta.confidence-basis). Primarily an upskilling resource. Relationships to TENs, Exposure Domains, Detection Signatures, and Resilience Measures are created by analysts in MISP, not precalculated here.

Category: *incident* - source: *Open sources* - total: *15* elements

[[HTML](https://www.misp-galaxy.org/scor-incidents)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-incidents.json)]

## SCOR Resilience Measures

[SCOR Resilience Measures](https://www.misp-galaxy.org/scor-resilience-measures) - Reference vocabulary for SCOR AN-RES values. Every value uses the TEN form AN-RES-Resilience Measure; individual measures are distinguished by meta.display_name and uuid. Each measure lists the TENs it protects in meta.tre-candidates (TRE reference notes in full TEN form, each with a description). This galaxy is the normalization bridge for resilience and mitigation content: each measure records equivalent controls from external frameworks (for example SPARTA, SPACE-SHIELD, DEFEND, NIST SP 800-160, CSA CCM) in meta.framework-mappings. The actual TRE relationships to TEN clusters are created by analysts in MISP, not precalculated here.

Category: *scor* - source: *https://misp-galaxy.org/scor-resilience-measures/* - total: *1* elements

[[HTML](https://www.misp-galaxy.org/scor-resilience-measures)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-resilience-measures.json)]

## SCOR Taxonomic Element Nomenclature

[SCOR Taxonomic Element Nomenclature](https://www.misp-galaxy.org/scor-tens) - Reference nomenclature for the 30 SCOR Taxonomic Elements (TENs) across the five METEORSTORM layers. Vocabulary follows METEORSTORM Quick Guide §8 Tables 8.1,8.5 exactly.

Category: *scor* - source: *https://misp-galaxy.org/scor-tens/* - total: *30* elements

[[HTML](https://www.misp-galaxy.org/scor-tens)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/scor-tens.json)]

## Sector

[Sector](https://www.misp-galaxy.org/sector) - Activity sectors

Category: *sector* - source: *CERT-EU* - total: *128* elements

[[HTML](https://www.misp-galaxy.org/sector)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sector.json)]

## Sigma-Rules

[Sigma-Rules](https://www.misp-galaxy.org/sigma-rules) - MISP galaxy cluster based on Sigma Rules.

Category: *rules* - source: *https://github.com/jstnk9/MISP/tree/main/misp-galaxy/sigma* - total: *3164* elements

[[HTML](https://www.misp-galaxy.org/sigma-rules)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sigma-rules.json)]

## Dark Patterns

[Dark Patterns](https://www.misp-galaxy.org/social-dark-patterns) - Dark Patterns are user interface that tricks users into making decisions that benefit the interface's holder to the expense of the user.

Category: *dark-patterns* - source: *CIRCL* - total: *19* elements

[[HTML](https://www.misp-galaxy.org/social-dark-patterns)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/social-dark-patterns.json)]

## SoD Matrix

[SoD Matrix](https://www.misp-galaxy.org/sod-matrix) - SOD Matrix

Category: *sod-matrix* - source: *https://github.com/cudeso/SoD-Matrix* - total: *276* elements

[[HTML](https://www.misp-galaxy.org/sod-matrix)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sod-matrix.json)]

## Software Vendor

[Software Vendor](https://www.misp-galaxy.org/software-vendor) - Top 1000 open-source organizations on GitHub (ranked by followers) with reference links and repository portfolio metadata.

Category: *actor* - source: *MISP Project* - total: *1000* elements

[[HTML](https://www.misp-galaxy.org/software-vendor)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/software-vendor.json)]

## SPARTA Mitigations

[SPARTA Mitigations](https://www.misp-galaxy.org/sparta-mitigations) - SPARTA countermeasures derived from the official STIX feed.

Category: *tool* - source: *https://sparta.aerospace.org/* - total: *268* elements

[[HTML](https://www.misp-galaxy.org/sparta-mitigations)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sparta-mitigations.json)]

## SPARTA Tactics

[SPARTA Tactics](https://www.misp-galaxy.org/sparta-tactics) - SPARTA tactics published by The Aerospace Corporation.

Category: *tool* - source: *https://sparta.aerospace.org/* - total: *9* elements

[[HTML](https://www.misp-galaxy.org/sparta-tactics)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sparta-tactics.json)]

## SPARTA Techniques

[SPARTA Techniques](https://www.misp-galaxy.org/sparta-techniques) - SPARTA techniques and sub-techniques derived from the official STIX feed.

Category: *tool* - source: *https://sparta.aerospace.org/* - total: *258* elements

[[HTML](https://www.misp-galaxy.org/sparta-techniques)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/sparta-techniques.json)]

## Stalkerware

[Stalkerware](https://www.misp-galaxy.org/stalkerware) - A list of stalkerware and watchware.

Category: *tool* - source: *https://github.com/AssoEchap/stalkerware-indicators* - total: *170* elements

[[HTML](https://www.misp-galaxy.org/stalkerware)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/stalkerware.json)]

## Stealer

[Stealer](https://www.misp-galaxy.org/stealer) - A list of malware stealer.

Category: *tool* - source: *Open Sources* - total: *26* elements

[[HTML](https://www.misp-galaxy.org/stealer)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/stealer.json)]

## STIX ACS Marking

STIX ACS Marking - Access Control Specification (ACS) data markings, as defined by the STIX 2.1 ACS marking extension. Clusters imported from STIX Marking Definitions carrying that extension. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *context* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-acs-marking.json)]

## STIX Attack Pattern

STIX Attack Pattern - Attack Patterns are a type of TTP that describe ways that adversaries attempt to compromise targets. Attack Patterns are used to help categorize attacks, generalize specific attacks to the patterns that they follow, and provide detailed information about how attacks are performed. Clusters imported from STIX Attack Pattern objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *technique* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-attack-pattern.json)]

## STIX Campaign

STIX Campaign - A Campaign is a grouping of adversarial behaviors that describes a set of malicious activities or attacks (sometimes called waves) that occur over a period of time against a specific set of targets. Campaigns usually have well defined objectives and may be part of an Intrusion Set. Clusters imported from STIX Campaign objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *named-threat* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-campaign.json)]

## STIX Course of Action

STIX Course of Action - A Course of Action is an action taken either to prevent an attack or to respond to an attack that is in progress. It may describe technical, automatable responses (applying patches, reconfiguring firewalls) but can also describe higher level actions like employee training or policy changes. Clusters imported from STIX Course of Action objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *defensive* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-course-of-action.json)]

## STIX Intrusion Set

STIX Intrusion Set - An Intrusion Set is a grouped set of adversarial behaviors and resources with common properties that is believed to be orchestrated by a single organization. An Intrusion Set may capture multiple Campaigns or other activities that are all tied together by shared attributes indicating a commonly known or unknown Threat Actor. Clusters imported from STIX Intrusion Set objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *named-threat* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-intrusion-set.json)]

## STIX Location

STIX Location - A Location represents a geographic location. The location may be described as any, some or all of the following: region (e.g., North America), civic address (e.g. New York, US), latitude and longitude. Clusters imported from STIX Location objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *victim* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-location.json)]

## STIX Malware

STIX Malware - Malware is a type of TTP that represents malicious code. It generally refers to a program that is inserted into a system, usually covertly. The intent is to compromise the confidentiality, integrity, or availability of the victim's data, applications, or operating system (OS) or otherwise annoy or disrupt the victim. Clusters imported from STIX Malware objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *named-threat* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-malware.json)]

## STIX Threat Actor

STIX Threat Actor - Threat Actors are actual individuals, groups, or organizations believed to be operating with malicious intent. A Threat Actor is not an Intrusion Set but may support or be affiliated with various Intrusion Sets, groups, or organizations over time. Clusters imported from STIX Threat Actor objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *named-threat* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-threat-actor.json)]

## STIX Tool

STIX Tool - Tools are legitimate software that can be used by threat actors to perform attacks. Knowing how and when threat actors use such tools can be important for understanding how campaigns are executed. Unlike malware, these tools or software packages are often found on a system and have legitimate purposes for power users, system administrators, network administrators, or even normal users. Clusters imported from STIX Tool objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *named-threat* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-tool.json)]

## STIX Vulnerability

STIX Vulnerability - A Vulnerability is a weakness or defect in the requirements, designs, or implementations of the computational logic (e.g., code) found in software and some hardware components (e.g., firmware) that can be directly exploited to negatively impact the confidentiality, integrity, or availability of that system. Clusters imported from STIX Vulnerability objects. Each cluster keeps the STIX version of the object it comes from (2.0, 2.1, ...) in its `spec_version` meta field.

Category: *context* - no default clusters

[[JSON](https://github.com/MISP/misp-galaxy/blob/main/galaxies/stix-vulnerability.json)]

## Surveillance Vendor

[Surveillance Vendor](https://www.misp-galaxy.org/surveillance-vendor) - List of vendors selling surveillance technologies including malware, interception devices or computer exploitation services.

Category: *actor* - source: *MISP Project* - total: *618* elements

[[HTML](https://www.misp-galaxy.org/surveillance-vendor)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/surveillance-vendor.json)]

## Target Information

[Target Information](https://www.misp-galaxy.org/target-information) - Description of targets of threat actors.

Category: *target* - source: *Various* - total: *241* elements

[[HTML](https://www.misp-galaxy.org/target-information)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/target-information.json)]

## Taxonomy of Fraud

[Taxonomy of Fraud](https://www.misp-galaxy.org/taxonomy-of-fraud) - Taxonomy of Fraud from the Stanford Center on Longevity (2015), including hierarchy nodes and attribute tags.

Category: *financial-fraud* - source: *https://longevity.stanford.edu/framework-for-a-taxonomy-of-fraud/* - total: *206* elements

[[HTML](https://www.misp-galaxy.org/taxonomy-of-fraud)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/taxonomy-of-fraud.json)]

## TDS

[TDS](https://www.misp-galaxy.org/tds) - TDS is a list of Traffic Direction System used by adversaries

Category: *tool* - source: *MISP Project* - total: *11* elements

[[HTML](https://www.misp-galaxy.org/tds)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tds.json)]

## Tea Matrix

[Tea Matrix](https://www.misp-galaxy.org/tea-matrix) - Tea Matrix

Category: *tea-matrix* - source: ** - total: *7* elements

[[HTML](https://www.misp-galaxy.org/tea-matrix)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tea-matrix.json)]

## Canada Listed Terrorist Entities

[Canada Listed Terrorist Entities](https://www.misp-galaxy.org/terrorist-groups) - Entities listed under Canada's Criminal Code as terrorist entities.

Category: *threat-actor* - source: *https://www.publicsafety.gc.ca/cnt/_xml/lstd-ntts-eng.xml* - total: *90* elements

[[HTML](https://www.misp-galaxy.org/terrorist-groups)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/terrorist-groups.json)]

## Threat Actor

[Threat Actor](https://www.misp-galaxy.org/threat-actor) - Known or estimated adversary groups targeting organizations and employees. Adversary groups are regularly confused with their initial operation or campaign. threat-actor-classification meta can be used to clarify the understanding of the threat-actor if also considered as operation, campaign or activity group.

Category: *actor* - source: *MISP Project* - total: *1145* elements

[[HTML](https://www.misp-galaxy.org/threat-actor)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/threat-actor.json)]

## Tidal Campaigns

[Tidal Campaigns](https://www.misp-galaxy.org/tidal-campaigns) - Tidal Campaigns Cluster

Category: *Campaigns* - source: *https://app-api.tidalcyber.com/api/v1/campaigns/* - total: *157* elements

[[HTML](https://www.misp-galaxy.org/tidal-campaigns)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-campaigns.json)]

## Tidal Groups

[Tidal Groups](https://www.misp-galaxy.org/tidal-groups) - Tidal Groups Galaxy

Category: *Threat Groups* - source: *https://app-api.tidalcyber.com/api/v1/groups/* - total: *281* elements

[[HTML](https://www.misp-galaxy.org/tidal-groups)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-groups.json)]

## Tidal References

[Tidal References](https://www.misp-galaxy.org/tidal-references) - Tidal References Cluster

Category: *References* - source: *https://app-api.tidalcyber.com/api/v1/references/* - total: *5219* elements

[[HTML](https://www.misp-galaxy.org/tidal-references)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-references.json)]

## Tidal Software

[Tidal Software](https://www.misp-galaxy.org/tidal-software) - Tidal Software Cluster

Category: *Software* - source: *https://app-api.tidalcyber.com/api/v1/software/* - total: *1321* elements

[[HTML](https://www.misp-galaxy.org/tidal-software)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-software.json)]

## Tidal Tactic

[Tidal Tactic](https://www.misp-galaxy.org/tidal-tactic) - Tidal Tactic Cluster

Category: *Tactic* - source: *https://app-api.tidalcyber.com/api/v1/tactic/* - total: *14* elements

[[HTML](https://www.misp-galaxy.org/tidal-tactic)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-tactic.json)]

## Tidal Technique

[Tidal Technique](https://www.misp-galaxy.org/tidal-technique) - Tidal Technique Cluster

Category: *Technique* - source: *https://app-api.tidalcyber.com/api/v1/technique/* - total: *211* elements

[[HTML](https://www.misp-galaxy.org/tidal-technique)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tidal-technique.json)]

## TLCTC - Top Level Cyber Threat Clusters

[TLCTC - Top Level Cyber Threat Clusters](https://www.misp-galaxy.org/tlctc) - TLCTC (Top Level Cyber Threat Clusters) is a cause-oriented cyber threat framework: exactly ten non-overlapping clusters, each defined by the generic vulnerability an attacker exploits rather than by the outcome of the attack. Attach every cluster whose generic vulnerability was exploited at a successful step of the attack path. Attempted or blocked steps carry no cluster, nor do system failures, errors in use, or actions within rights an accountable grantor conferred (abuse of rights): those are operational risk. Clusters follow TLCTC v2.8. Each cluster is related to the MITRE ATT&CK Enterprise v20 techniques whose TLCTC mapping names it, as the sole classification, as one alternative, or as a step of a sequence. A link says the cluster appears in that mapping, not that every use of the technique exploits it: classify each step of the observed path (for example, acquiring a credential and using it are separate steps, and only the use is #4 Identity Theft). The full mapping with its rationale is at https://www.tlctc.net/tlctc-mitre-enterprise.html.

Category: *threat-cluster* - source: *https://github.com/Barnes70/TLCTC* - total: *10* elements

[[HTML](https://www.misp-galaxy.org/tlctc)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tlctc.json)]

## Threat Matrix for storage services

[Threat Matrix for storage services](https://www.misp-galaxy.org/tmss) - Microsoft Defender for Cloud threat matrix for storage services contains attack tactics, techniques and mitigations relevant storage services delivered by cloud providers.

Category: *tmss* - source: *https://github.com/microsoft/Threat-matrix-for-storage-services* - total: *40* elements

[[HTML](https://www.misp-galaxy.org/tmss)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tmss.json)]

## Tool

[Tool](https://www.misp-galaxy.org/tool) - threat-actor-tools is an enumeration of tools used by adversaries. The list includes malware but also common software regularly used by the adversaries.

Category: *tool* - source: *MISP Project* - total: *675* elements

[[HTML](https://www.misp-galaxy.org/tool)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/tool.json)]

## UAVs/UCAVs

[UAVs/UCAVs](https://www.misp-galaxy.org/uavs) - OSINT Database of Unmanned Combat Aerial Vehicle

Category: *Military equipment* - source: *OSINT* - total: *1216* elements

[[HTML](https://www.misp-galaxy.org/uavs)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/uavs.json)]

## UKHSA Culture Collections

[UKHSA Culture Collections](https://www.misp-galaxy.org/ukhsa-culture-collections) - UK Health Security Agency Culture Collections represent deposits of cultures that consist of expertly preserved, authenticated cell lines and microbial strains of known provenance.

Category: *virus* - source: *https://www.culturecollections.org.uk* - total: *6638* elements

[[HTML](https://www.misp-galaxy.org/ukhsa-culture-collections)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/ukhsa-culture-collections.json)]

## VERIS Framework

[VERIS Framework](https://www.misp-galaxy.org/veris-framework) - VERIS taxonomy for describing cybersecurity incidents, including categories and enumerated values.

Category: *framework* - source: *https://github.com/vz-risk/veris* - total: *2207* elements

[[HTML](https://www.misp-galaxy.org/veris-framework)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/veris-framework.json)]

## Wiper

[Wiper](https://www.misp-galaxy.org/wiper) - Wiper malware is an enumeration of destructive malware families designed to delete, overwrite, or otherwise irreversibly damage files and systems on compromised infrastructure.

Category: *tool* - source: *MISP Project* - total: *60* elements

[[HTML](https://www.misp-galaxy.org/wiper)] - [[JSON](https://github.com/MISP/misp-galaxy/blob/main/clusters/wiper.json)]


# Online documentation

The [misp-galaxy.org](https://misp-galaxy.org) website provides an easily navigable resource for all MISP galaxy clusters.

A [readable PDF overview of the MISP galaxy is available](https://www.misp.software/galaxy.pdf) or [HTML](https://www.misp.software/galaxy.html) and generated from the JSON.

## How to contribute?

- [Read the contribution document](CONTRIBUTE.md)

## License

The MISP galaxy (JSON files) are dual-licensed under:

- [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/legalcode) (CC0 1.0) - Public Domain Dedication.

or

~~~~
 Copyright (c) 2015-2025 Alexandre Dulaunoy - a@foo.be
 Copyright (c) 2015-2025 CIRCL - Computer Incident Response Center Luxembourg
 Copyright (c) 2015-2025 Andras Iklody
 Copyright (c) 2015-2025 Raphael Vinot
 Copyright (c) 2015-2025 Deborah Servili
 Copyright (c) 2016-2025 Various contributors to MISP Project

 Redistribution and use in source and binary forms, with or without modification,
 are permitted provided that the following conditions are met:

    1. Redistributions of source code must retain the above copyright notice,
       this list of conditions and the following disclaimer.
    2. Redistributions in binary form must reproduce the above copyright notice,
       this list of conditions and the following disclaimer in the documentation
       and/or other materials provided with the distribution.

 THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
 ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
 WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED.
 IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT,
 INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
 BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
 DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
 LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
 OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED
 OF THE POSSIBILITY OF SUCH DAMAGE.
~~~~~
