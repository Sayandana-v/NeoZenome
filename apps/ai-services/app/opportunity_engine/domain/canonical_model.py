"""Canonical Domain Model for AI Drug Opportunity Discovery Engine.

Defines rich, validated Pydantic v2 domain models for all 43 core entities,
supporting entity resolution across developmental aliases, multi-target biology,
clinical trial outcomes, intellectual property, and auditable decision governance.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import date, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# ==============================================================================
# Enumerations
# ==============================================================================

class StrategicAction(StrEnum):
    PURSUE = "PURSUE"
    INVESTIGATE = "INVESTIGATE"
    PARTNER = "PARTNER"
    LICENSE = "LICENSE"
    MONITOR = "MONITOR"
    AVOID = "AVOID"


class DevelopmentStage(StrEnum):
    PRECLINICAL = "Preclinical"
    IND_ENABLING = "IND-enabling"
    PHASE_I = "Phase I"
    PHASE_IB = "Phase Ib"
    PHASE_II = "Phase II"
    PHASE_II_III = "Phase II/III"
    PHASE_III = "Phase III"
    REGULATORY_REVIEW = "Regulatory review"
    APPROVED = "Approved"
    WITHDRAWN = "Withdrawn"
    TERMINATED = "Terminated"
    DISCONTINUED = "Discontinued"


# Alias ClinicalStage to DevelopmentStage for full clinical terminology interchangeability
ClinicalStage = DevelopmentStage


class TrialPhase(StrEnum):
    PHASE_I = "Phase I"
    PHASE_IB = "Phase Ib"
    PHASE_II = "Phase II"
    PHASE_II_III = "Phase II/III"
    PHASE_III = "Phase III"
    PHASE_IV = "Phase IV"
    EARLY_PHASE_1 = "Early Phase 1"
    NOT_APPLICABLE = "Not Applicable"


class TrialLifecycleStatus(StrEnum):
    PHASE_I = "Phase I"
    PHASE_IB = "Phase Ib"
    PHASE_II = "Phase II"
    PHASE_II_III = "Phase II/III"
    PHASE_III = "Phase III"
    REGULATORY_REVIEW = "Regulatory review"
    APPROVED = "Approved"
    WITHDRAWN = "Withdrawn"
    TERMINATED = "Terminated"
    DISCONTINUED = "Discontinued"
    ACTIVE_NOT_RECRUITING = "Active, not recruiting"
    RECRUITING = "Recruiting"
    COMPLETED = "Completed"
    SUSPENDED = "Suspended"
    NOT_YET_RECRUITING = "Not yet recruiting"
    UNKNOWN = "Unknown"


class ModalityCode(StrEnum):
    SMALL_MOLECULE = "SMALL_MOLECULE"
    ANTIBODY = "ANTIBODY"
    ADC = "ADC"
    PROTEIN = "PROTEIN"
    PEPTIDE = "PEPTIDE"
    CELL_THERAPY = "CELL_THERAPY"
    GENE_THERAPY = "GENE_THERAPY"
    RNA_THERAPY = "RNA_THERAPY"
    RADIOPHARMACEUTICAL = "RADIOPHARMACEUTICAL"
    VACCINE = "VACCINE"
    OTHER = "OTHER"


class EvidencePolarity(StrEnum):
    SUPPORTING = "SUPPORTING"
    CONTRADICTING = "CONTRADICTING"
    CONTRADICTORY = "CONTRADICTORY"
    NEUTRAL = "NEUTRAL"
    UNKNOWN = "UNKNOWN"


class ScientificEvidenceState(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    UNKNOWN = "unknown"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CONFLICTING_EVIDENCE = "conflicting_evidence"
    AI_INFERENCE = "ai_inference"
    VERIFIED_FACT = "verified_fact"


class AliasType(StrEnum):
    GENERIC_NAME = "generic_name"
    BRAND_NAME = "brand_name"
    FORMER_NAME = "former_name"
    CHEMICAL_NAME = "chemical_name"
    LABORATORY_CODE = "laboratory_code"
    COMPANY_CODE = "company_code"
    DEVELOPMENT_CODE = "development_code"
    SYNONYM = "synonym"


class RegulatoryAuthority(StrEnum):
    FDA = "FDA"
    EMA = "EMA"
    PMDA = "PMDA"
    NMPA = "NMPA"
    MHRA = "MHRA"
    HEALTH_CANADA = "Health_Canada"


class RegulatoryEventType(StrEnum):
    IND_CLEARED = "IND_cleared"
    ORPHAN_DESIGNATION = "orphan_designation"
    FAST_TRACK = "fast_track"
    BREAKTHROUGH_THERAPY = "breakthrough_therapy"
    PRIORITY_REVIEW = "priority_review"
    NDA_BLA_ACCEPTED = "NDA_BLA_accepted"
    APPROVAL = "approval"
    COMPLETE_RESPONSE_LETTER = "complete_response_letter"
    CLINICAL_HOLD = "clinical_hold"


class AuditEventType(StrEnum):
    ASSET_CREATED = "ASSET_CREATED"
    ALIAS_ATTACHED = "ALIAS_ATTACHED"
    DEV_CODE_ATTACHED = "DEV_CODE_ATTACHED"
    ASSET_MERGED = "ASSET_MERGED"
    DECISION_RATIFIED = "DECISION_RATIFIED"
    DECISION_OVERRIDDEN = "DECISION_OVERRIDDEN"
    EVIDENCE_INGESTED = "EVIDENCE_INGESTED"
    SCORE_RECALCULATED = "SCORE_RECALCULATED"


# ==============================================================================
# Helper Normalizer
# ==============================================================================

def normalize_key(value: str) -> str:
    """Normalize text keys, code names, and synonyms for robust resolution."""
    cleaned = unicodedata.normalize("NFKC", value).strip().upper()
    return re.sub(r"[\s\-_]+", "", cleaned)


# ==============================================================================
# 1. Organization & User
# ==============================================================================

class Organization(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    slug: str
    tier: str = "enterprise"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    organization_id: UUID | None = None
    email: str
    full_name: str
    role: str = "researcher"
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 2. Company, Institution, Stakeholder Roles, and Ownership Tracking
# ==============================================================================

class DealType(StrEnum):
    ACQUISITION = "acquisition"
    ASSET_TRANSFER = "asset_transfer"
    LICENSE = "license"
    CO_DEVELOPMENT = "co_development"
    OPTION = "option"
    PARTNERSHIP = "partnership"
    TERMINATION = "termination"


class Company(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    normalized_name: str = ""
    ticker: str | None = None
    country: str | None = None
    headquarters: str | None = None
    company_type: str = "pharma"  # pharma, biotech, specialty, academic, etc.
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("normalized_name", mode="before")
    @classmethod
    def set_normalized(cls, v: str, info: Any) -> str:
        if not v and "name" in info.data:
            return normalize_key(info.data["name"])
        return v or ""


class Institution(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    normalized_name: str = ""
    institution_type: str = "research_institute"  # research_institute, university, hospital, cancer_center
    city: str | None = None
    country: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("normalized_name", mode="before")
    @classmethod
    def set_normalized(cls, v: str, info: Any) -> str:
        if not v and "name" in info.data:
            return normalize_key(info.data["name"])
        return v or ""


class Developer(BaseModel):
    """Clinical and preclinical drug developer entity."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    role_description: str = "Lead Clinical Development"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Sponsor(BaseModel):
    """IND/CTA regulatory and trial sponsor entity."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    sponsor_type: str = "industry"  # industry, academic, cooperative_group, government
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Owner(BaseModel):
    """Current or historical legal intellectual property and asset title owner."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    ownership_type: str = "commercial_sponsor"  # commercial_sponsor, academic_inventor, holding_company
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Partner(BaseModel):
    """Strategic co-development, commercialization, or regional partner entity."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    scope: str = "Co-Development & Commercialization"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Licensor(BaseModel):
    """Out-licensing rights holder entity granting asset rights."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    jurisdiction: str = "Global"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Licensee(BaseModel):
    """In-licensing entity receiving development/commercial rights."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    institution_id: UUID | None = None
    territory: str = "Global"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Acquirer(BaseModel):
    """Corporate or asset acquiring entity executing buyout or asset acquisition."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_id: UUID | None = None
    acquisition_date: date | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AssetOwnershipTransfer(BaseModel):
    """Chronological ownership log and business transaction history tracking asset stewardship over time.

    Supports:
    - acquisition (e.g. Pfizer acquires Seagen -> Tucatinib ownership transferred)
    - asset transfer (e.g. Spectrum transfers Poziotinib)
    - license (e.g. Zymeworks out-licenses Zanidatamab to Jazz Pharmaceuticals)
    - co-development (e.g. BeiGene co-develops in Asia-Pacific)
    - option (e.g. Option agreement prior to license exercise)
    - partnership (e.g. Research alliance)
    - termination (e.g. Handback of rights or alliance dissolved)
    """
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    deal_type: DealType
    effective_date: date
    end_date: date | None = None

    # Counterparties
    from_entity_name: str | None = None
    from_entity_id: UUID | None = None
    to_entity_name: str | None = None
    to_entity_id: UUID | None = None

    # Specific roles in transaction
    licensor: str | None = None
    licensee: str | None = None
    partner: str | None = None
    acquirer: str | None = None

    # Deal Terms & Territorial Scope
    territory: str = "Global"
    scope: str = "Development and Commercialization Rights"
    is_exclusive: bool = True
    disclosed_upfront_usd: int | None = None
    disclosed_milestones_usd: int | None = None
    royalty_rate_pct: str | None = None

    # Status & Provenance
    is_active: bool = True
    termination_reason: str | None = None
    source_citation: str = ""
    source_url: str | None = None
    is_verified: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 3. Target, Gene, Protein, Pathway
# ==============================================================================

class Pathway(BaseModel):
    """Biological signaling or metabolic pathway (e.g., RTK-MAPK, PI3K-AKT-mTOR, Estrogen Receptor Signaling, DNA Damage Repair)."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    identifier: str | None = None  # e.g., KEGG:hsa04012, Reactome:R-HSA-1257604, GO:0007173
    category: str = "signal_transduction"
    description: str | None = None
    gene_ids: list[UUID] = Field(default_factory=list)
    target_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Gene(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    hgnc_symbol: str
    hgnc_id: str | None = None
    entrez_id: str | None = None
    ensembl_id: str | None = None
    full_name: str
    chromosome: str | None = None
    pathway_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Protein(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    uniprot_id: str
    gene_id: UUID | None = None
    protein_name: str
    sequence_length: int | None = None
    molecular_weight: float | None = None
    isoforms: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Target(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    symbol: str
    name: str
    gene_id: UUID | None = None
    protein_id: UUID | None = None
    pathway_ids: list[UUID] = Field(default_factory=list)
    target_class: str = "kinase"  # kinase, nuclear_receptor, gpcr, ion_channel, enzyme, surface_antigen, etc.
    validation_level: str = "clinically_validated"  # clinically_validated, preclinically_validated, exploratory
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 4. Disease, Indication, CancerSubtype
# ==============================================================================

class Disease(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    mesh_id: str | None = None
    icd10_code: str | None = None
    doid: str | None = None
    category: str = "oncology"  # oncology, rare_disease, immunology, neurology, etc.
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Indication(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    disease_id: UUID | None = None
    name: str
    setting: str | None = "second_line"
    line_of_therapy: int | None = 2
    prevalence_annual: int | None = None
    subtype_ids: list[UUID] = Field(default_factory=list)
    biomarker_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CancerSubtype(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    disease_id: UUID | None = None
    indication_id: UUID | None = None
    name: str
    receptor_status: str | None = None  # e.g., ER+/HER2-, HER2-amplified, KRAS-G12C+, Triple-Negative, etc.
    histology: str | None = None
    frequency_percentage: float | None = None
    biomarker_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 5. Biomarker & Mutation
# ==============================================================================

class Biomarker(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    target_id: UUID | None = None
    gene_id: UUID | None = None
    biomarker_type: str = "mutation"  # mutation, amplification, fusion, expression, loss, msi, tmb
    diagnostic_test_available: bool = True
    cdx_test_name: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Mutation(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    biomarker_id: UUID | None = None
    gene_id: UUID | None = None
    target_id: UUID | None = None
    protein_change: str  # e.g., 'Y537S', 'A775_G776insYVMA', 'G12D', 'T790M'
    exon: int | None = None
    functional_consequence: str = "activating"  # activating, resistance_gatekeeper, loss_of_function, unknown
    resistance_mechanism_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 6. Modality & MechanismOfAction
# ==============================================================================

class Modality(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    code: ModalityCode = ModalityCode.SMALL_MOLECULE
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MechanismOfAction(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    target_id: UUID | None = None
    pathway_id: UUID | None = None
    name: str
    binding_type: str = "irreversible_covalent"  # irreversible_covalent, reversible_competitive, allosteric, degrader_protac, antagonist, agonist, etc.
    selectivity_profile: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 7. Asset Identification, Development Codes, Aliases
# ==============================================================================

class AssetDevelopmentCode(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID = Field(default_factory=uuid4)
    code: str
    normalized_code: str = ""
    originator_company_id: UUID | None = None
    is_primary: bool = False
    notes: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("normalized_code", mode="before")
    @classmethod
    def set_normalized(cls, v: str, info: Any) -> str:
        if not v and "code" in info.data:
            return normalize_key(info.data["code"])
        return v or ""


class AssetAlias(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID = Field(default_factory=uuid4)
    alias: str
    normalized_alias: str = ""
    alias_type: AliasType = AliasType.SYNONYM
    is_primary_for_type: bool = False
    verification_state: str = "verified"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    source_context: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("normalized_alias", mode="before")
    @classmethod
    def set_normalized(cls, v: str, info: Any) -> str:
        if not v and "alias" in info.data:
            return normalize_key(info.data["alias"])
        return v or ""


class AssetIdentity(BaseModel):
    """Encapsulates the complete identity composite, synonyms, and resolution fingerprints for an asset."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    preferred_name: str
    generic_name: str | None = None
    development_code: str = ""
    former_names: list[str] = Field(default_factory=list)
    company_codes: list[str] = Field(default_factory=list)
    aliases: list[AssetAlias] = Field(default_factory=list)
    registry_identifiers: dict[str, str] = Field(default_factory=dict)
    normalized_tokens: list[str] = Field(default_factory=list)
    resolution_hash: str = ""
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @model_validator(mode="after")
    def compute_tokens_and_hash(self) -> AssetIdentity:
        tokens: set[str] = set()
        if self.preferred_name:
            tokens.add(normalize_key(self.preferred_name))
        if self.generic_name:
            tokens.add(normalize_key(self.generic_name))
        if self.development_code:
            tokens.add(normalize_key(self.development_code))
        for fn in self.former_names:
            if fn:
                tokens.add(normalize_key(fn))
        for cc in self.company_codes:
            if cc:
                tokens.add(normalize_key(cc))
        for al in self.aliases:
            if al.alias:
                tokens.add(normalize_key(al.alias))
        for reg_val in self.registry_identifiers.values():
            if reg_val:
                tokens.add(normalize_key(reg_val))

        cleaned_tokens = sorted(list(tokens - {""}))
        self.normalized_tokens = cleaned_tokens
        if not self.resolution_hash:
            token_blob = "|".join(cleaned_tokens).encode("utf-8")
            self.resolution_hash = hashlib.sha256(token_blob).hexdigest()
        return self

    def matches(self, term: str) -> bool:
        """Check if any identity token exactly matches the normalized query."""
        norm_t = normalize_key(term)
        return bool(norm_t and norm_t in self.normalized_tokens)


class AssetRelationshipPredicate(StrEnum):
    TARGETS = "TARGETS"
    HAS_MODALITY = "HAS_MODALITY"
    ACTS_VIA_MECHANISM = "ACTS_VIA_MECHANISM"
    MODULATES_PATHWAY = "MODULATES_PATHWAY"
    INDICATED_FOR = "INDICATED_FOR"
    ASSOCIATED_WITH_DISEASE = "ASSOCIATED_WITH_DISEASE"
    SUBTYPE_CLASSIFIED = "SUBTYPE_CLASSIFIED"
    STRATIFIED_BY_BIOMARKER = "STRATIFIED_BY_BIOMARKER"
    ENROLLS_POPULATION = "ENROLLS_POPULATION"
    AT_DEVELOPMENT_STAGE = "AT_DEVELOPMENT_STAGE"
    OWNED_BY = "OWNED_BY"
    DEVELOPED_BY = "DEVELOPED_BY"
    SPONSORED_BY = "SPONSORED_BY"
    ORIGINATED_BY = "ORIGINATED_BY"
    COMBINED_WITH = "COMBINED_WITH"
    COMPETES_WITH = "COMPETES_WITH"
    HAS_RESISTANCE_MECHANISM = "HAS_RESISTANCE_MECHANISM"
    OVERCOMES_RESISTANCE = "OVERCOMES_RESISTANCE"


class DomainRelationshipPredicate(StrEnum):
    """Semantic graph ontology predicates connecting all biological and clinical entities."""
    # Gene / Protein / Target / Pathway
    ENCODES = "ENCODES"                          # Gene -> Protein
    TARGET_DERIVED_FROM = "TARGET_DERIVED_FROM"  # Target -> Gene / Protein
    PART_OF_PATHWAY = "PART_OF_PATHWAY"          # Target / Gene -> Pathway
    MODULATES_PATHWAY = "MODULATES_PATHWAY"      # MoA / Drug -> Pathway

    # Biomarker / Mutation / Resistance
    HARBORS_MUTATION = "HARBORS_MUTATION"        # Gene / Protein / Biomarker -> Mutation
    STRATIFIES = "STRATIFIES"                    # Biomarker -> Indication / Subtype / Population
    CONCURRENT_WITH = "CONCURRENT_WITH"          # Mutation -> Mutation / Biomarker
    CONFERS_RESISTANCE = "CONFERS_RESISTANCE"    # Mutation / Pathway -> ResistanceMechanism
    OVERCOMES_RESISTANCE = "OVERCOMES_RESISTANCE"# Combination / Asset -> ResistanceMechanism

    # Disease / Indication / Subtype / Patient Population
    HAS_INDICATION = "HAS_INDICATION"            # Disease -> Indication
    CLASSIFIED_AS_SUBTYPE = "CLASSIFIED_AS_SUBTYPE" # Indication / Disease -> CancerSubtype
    POPULATION_DEFINED_BY = "POPULATION_DEFINED_BY" # PatientPopulation -> Biomarker / Subtype
    TREATS = "TREATS"                            # Asset / Combination -> Indication

    # Mechanism / Modality / Combination
    ACTS_VIA_MECHANISM = "ACTS_VIA_MECHANISM"    # Asset -> MoA
    HAS_MODALITY = "HAS_MODALITY"                # Asset -> Modality
    SYNERGIZES_WITH = "SYNERGIZES_WITH"          # Combination -> Partner


class AssetRelationship(BaseModel):
    """Directional, typed semantic relationship linking an asset to its biological and business ecosystem."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    subject_asset_id: UUID
    predicate: AssetRelationshipPredicate
    object_entity_id: UUID = Field(default_factory=uuid4)
    object_entity_type: str = "target"
    object_entity_name: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    verification_state: str = "verified"
    attributes: dict[str, Any] = Field(default_factory=dict)
    evidence_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class DomainRelationship(BaseModel):
    """Universal directional edge connecting any two domain entities in the oncology knowledge graph."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    source_entity_id: UUID
    source_entity_type: str  # e.g., 'Target', 'Gene', 'Pathway', 'Disease', 'Biomarker', 'Mutation', 'ResistanceMechanism', 'Combination'
    predicate: DomainRelationshipPredicate
    target_entity_id: UUID
    target_entity_type: str  # e.g., 'Pathway', 'Protein', 'Indication', 'ResistanceMechanism'
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    verification_state: str = "verified"  # verified, inferred, hypothesis
    evidence_ids: list[UUID] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 8. Trial, Study, TrialArm, Intervention, Population, Endpoint, AdverseEvent, TrialStatusHistory
# ==============================================================================

class TrialArm(BaseModel):
    """Arm or cohort within a clinical study or trial."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    arm_label: str
    arm_type: str = "experimental"  # experimental, active_comparator, placebo_comparator, sham_comparator, no_intervention, other
    description: str | None = None
    cohort_size: int | None = None
    intervention_names: list[str] = Field(default_factory=list)
    intervention_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Intervention(BaseModel):
    """Investigational or comparator agent administered in a clinical trial."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    arm_id: UUID | None = None
    asset_id: UUID | None = None
    name: str
    intervention_type: str = "drug"  # drug, biological, dietary_supplement, combination_product, device, procedure, radiation, genetic, other
    description: str | None = None
    dosage_form: str | None = None
    dose_regimen: str | None = None
    is_investigational: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Population(BaseModel):
    """Clinical trial patient population, cohort definition, and inclusion/exclusion criteria."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    asset_id: UUID | None = None
    population_name: str
    condition: str | None = None
    disease_id: UUID | None = None
    indication_id: UUID | None = None
    cancer_subtype_id: UUID | None = None
    cancer_subtype: str | None = None
    biomarker_ids: list[UUID] = Field(default_factory=list)
    biomarker_criteria: list[str] = Field(default_factory=list)
    mutation_ids: list[UUID] = Field(default_factory=list)
    prior_lines: str | None = None  # e.g., '1L', '2L+', 'endocrine_pretreated'
    line_of_therapy: str | None = None
    cns_metastases_allowed: bool | None = None
    cns_metastases_benefit: bool = True
    match_score: float = Field(default=80.0, ge=0.0, le=100.0)
    inclusion_criteria: list[str] = Field(default_factory=list)
    exclusion_criteria: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Endpoint(BaseModel):
    """Protocol-defined primary, secondary, or exploratory clinical trial endpoint."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    endpoint_title: str
    endpoint_type: str = "primary"  # primary, secondary, exploratory, other
    metric: str | None = None  # ORR, PFS, OS, DCR, DoR
    time_frame: str | None = None
    description: str | None = None
    is_met: bool | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AdverseEvent(BaseModel):
    """Documented adverse event, toxicity, or safety observation from a clinical trial or study."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    arm_id: UUID | None = None
    asset_id: UUID | None = None
    term: str  # e.g., 'Diarrhea', 'Interstitial Lung Disease', 'Transaminase elevation'
    category: str | None = None  # Gastrointestinal, Pulmonary, Hepatic, Hematologic
    grade: str | None = "Grade 3+"  # All Grades, Grade 1-2, Grade 3, Grade 4, Grade 3+, Grade 5
    affected_count: int | None = None
    total_evaluated: int | None = None
    frequency_pct: float | None = None
    is_serious: bool = False
    dose_limiting: bool = False
    treatment_emergent: bool = True
    source_citation: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TrialStatusHistory(BaseModel):
    """Temporal milestone status progression and lifecycle log for a clinical trial."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    nct_id: str
    as_of_date: date
    overall_status: str
    normalized_stage: DevelopmentStage = DevelopmentStage.PHASE_II
    why_stopped: str | None = None
    enrollment: int | None = None
    results_posted: bool = False
    change_summary: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ClinicalOutcome(BaseModel):
    """Observed clinical efficacy result, response metric, or survival benchmark."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID
    asset_id: UUID | None = None
    arm_id: UUID | None = None
    endpoint_id: UUID | None = None
    endpoint_name: str
    endpoint_type: str = "primary"
    cohort_description: str | None = None
    metric: str | None = None  # ORR, mPFS, mOS, DCR, DoR
    response_rate: float | None = None
    median_months: float | None = None
    hazard_ratio: float | None = None
    confidence_interval: str | None = None
    p_value: float | None = None
    sample_size: int | None = None
    is_statistically_significant: bool | None = None
    observation_state: ScientificEvidenceState = ScientificEvidenceState.VERIFIED_FACT
    source_citation: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Trial(BaseModel):
    """Clinical trial registry record and clinical investigation entity."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    nct_id: str
    brief_title: str
    official_title: str | None = None
    phase: str = "Phase 2"
    overall_status: str = "Active, not recruiting"
    normalized_stage: DevelopmentStage = DevelopmentStage.PHASE_II
    sponsor_id: UUID | None = None
    sponsor_name: str | None = None
    collaborators: list[str] = Field(default_factory=list)
    enrollment: int | None = None
    start_date: date | None = None
    primary_completion_date: date | None = None
    completion_date: date | None = None
    results_first_posted: date | None = None
    study_type: str = "interventional"
    allocation: str | None = None
    intervention_model: str | None = None
    masking: str | None = None
    primary_purpose: str | None = None
    why_stopped: str | None = None
    arms: list[TrialArm] = Field(default_factory=list)
    interventions: list[Intervention] = Field(default_factory=list)
    populations: list[Population] = Field(default_factory=list)
    endpoints: list[Endpoint] = Field(default_factory=list)
    outcomes: list[ClinicalOutcome] = Field(default_factory=list)
    adverse_events: list[AdverseEvent] = Field(default_factory=list)
    status_history: list[TrialStatusHistory] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Study(BaseModel):
    """Clinical study protocol and translational trial aggregate."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    trial_id: UUID | None = None
    name: str
    study_code: str | None = None
    study_type: str = "interventional_trial"
    lead_institution_id: UUID | None = None
    lead_institution_name: str | None = None
    protocol_id: str | None = None
    phase: str | None = None
    description: str | None = None
    trials: list[Trial] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Publication(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    pmid: str | None = None
    doi: str | None = None
    pmcid: str | None = None
    title: str
    journal: str | None = None
    publication_year: int
    published_date: date | None = None
    url: str | None = None
    authors: list[str] = Field(default_factory=list)
    abstract: str | None = None


# ==============================================================================
# 9. Evidence Architecture: Source, Extraction, Observation, Claim, Quality, Confidence, Temporal Scope
# ==============================================================================

class SourceType(StrEnum):
    PUBLICATION = "publication"
    CLINICAL_TRIAL = "clinical_trial"
    REGULATORY_SOURCE = "regulatory_source"
    PATENT = "patent"
    COMPANY_SOURCE = "company_source"
    CONFERENCE_ABSTRACT = "conference_abstract"
    SCIENTIFIC_DATABASE = "scientific_database"
    INSTITUTIONAL_SOURCE = "institutional_source"


class ProspectiveOrRetrospective(StrEnum):
    PROSPECTIVE = "prospective"
    RETROSPECTIVE = "retrospective"
    NOT_APPLICABLE = "not_applicable"


class ExtractionMethod(StrEnum):
    LLM_STRUCTURED_EXTRACTION = "llm_structured_extraction"
    REGEX_PIPELINE = "regex_pipeline"
    CURATED_EXPERT = "curated_expert"
    OCR_TABLE_PARSER = "ocr_table_parser"


class RiskOfBias(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    UNCLEAR = "unclear"


class QualityGrade(StrEnum):
    GRADE_A_HIGH = "GRADE_A_HIGH"
    GRADE_B_MODERATE = "GRADE_B_MODERATE"
    GRADE_C_LOW = "GRADE_C_LOW"
    GRADE_D_VERY_LOW = "GRADE_D_VERY_LOW"


class ConfidenceLevel(StrEnum):
    VERY_HIGH = "very_high"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"


class ClaimType(StrEnum):
    EFFICACY = "efficacy"
    SELECTIVITY = "selectivity"
    SAFETY_TOLERABILITY = "safety_tolerability"
    CNS_PENETRATION = "cns_penetration"
    RESISTANCE_RISK = "resistance_risk"
    COMMERCIAL_FTO = "commercial_fto"


class EvidenceTemporalScope(BaseModel):
    """Temporal validity coordinates ensuring point-in-time anti-leakage compliance."""
    model_config = ConfigDict(from_attributes=True)
    valid_from: date
    valid_to: date | None = None
    as_of_date: date
    is_current: bool = True
    cutoff_compliant: bool = True


class EvidenceQuality(BaseModel):
    """Systematic evidence appraisal based on modified GRADE principles and risk-of-bias."""
    model_config = ConfigDict(from_attributes=True)
    quality_score: float = Field(ge=0.0, le=100.0, default=85.0)
    methodological_rigor: float = Field(ge=0.0, le=100.0, default=85.0)
    risk_of_bias: RiskOfBias = RiskOfBias.LOW
    reproducibility_flag: bool = True
    quality_grade: QualityGrade = QualityGrade.GRADE_A_HIGH
    scoring_breakdown: dict[str, float] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)


class EvidenceConfidence(BaseModel):
    """Calibrated statistical epistemic uncertainty and confidence interval bounds."""
    model_config = ConfigDict(from_attributes=True)
    score: float = Field(ge=0.0, le=1.0, default=0.90)
    confidence_interval_low: float | None = None
    confidence_interval_high: float | None = None
    confidence_level: ConfidenceLevel = ConfidenceLevel.HIGH
    epistemic_uncertainty: float = Field(ge=0.0, le=1.0, default=0.10)
    aleatoric_uncertainty: float = Field(ge=0.0, le=1.0, default=0.05)
    calibration_notes: str | None = None


class EvidenceCitation(BaseModel):
    """Formatted academic and regulatory citation with stable persistent identifiers."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    source_id: UUID
    formatted_citation: str
    short_citation: str
    doi: str | None = None
    pmid: str | None = None
    nct_id: str | None = None
    patent_number: str | None = None
    url: str | None = None
    citation_style: str = "vancouver"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class EvidenceSource(BaseModel):
    """
    Evidence source provenance capturing all 16 required attributes:
    source_type, source_id, title, authors, organization, publication_date,
    retrieval_date, study_type, phase, species, model, sample_size,
    peer_reviewed / peer_review_status, prospective_or_retrospective, quality, confidence.
    """
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    source_type: SourceType
    source_id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    organization: str
    publication_date: date
    retrieval_date: date
    url_reference: str = ""
    study_type: str = "interventional_trial"
    phase: str | None = None
    species: str | None = "Human"
    model: str | None = None
    sample_size: int | None = None
    peer_reviewed: bool = True
    peer_review_status: str | None = None
    prospective_or_retrospective: ProspectiveOrRetrospective = ProspectiveOrRetrospective.NOT_APPLICABLE
    quality_score: float = Field(ge=0.0, le=100.0, default=85.0)
    confidence: float = Field(ge=0.0, le=1.0, default=0.90)
    temporal_validity: EvidenceTemporalScope | None = None
    quality: EvidenceQuality | None = None
    confidence_details: EvidenceConfidence | None = None
    citation: EvidenceCitation | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class EvidenceExtraction(BaseModel):
    """Exact raw passage anchor, coordinate location, and extraction method provenance."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    source_id: UUID
    source_location: str
    extracted_text: str
    extraction_method: ExtractionMethod = ExtractionMethod.LLM_STRUCTURED_EXTRACTION
    extractor_model: str | None = "DeepMind-BioExtractor-v2"
    confidence: float = Field(ge=0.0, le=1.0, default=0.90)
    extracted_date: date = Field(default_factory=date.today)
    validation_status: str = "validated"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class EvidenceObservation(BaseModel):
    """
    Normalized scientific observation anchored in verified evidence.
    CRITICAL RULE: Every observation must reference its evidence via evidence_id.
    """
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    evidence_id: UUID = Field(default_factory=uuid4)
    extraction_id: UUID | None = None
    source_id: UUID = Field(default_factory=uuid4)
    source_ref: str = ""
    asset_id: UUID
    entity: str = ""
    parameter_name: str
    extracted_text_or_value: str = ""
    observed_value: str = ""
    normalized_value: float = 0.0
    numeric_value: float | None = None
    unit: str | None = None
    observation_date: date = Field(default_factory=date.today)
    source_location: str = ""
    statistical_significance: str | None = None
    extraction_method: ExtractionMethod = ExtractionMethod.LLM_STRUCTURED_EXTRACTION
    confidence: float = Field(ge=0.0, le=1.0, default=0.90)
    polarity: EvidencePolarity = EvidencePolarity.SUPPORTING
    observation_state: ScientificEvidenceState = ScientificEvidenceState.VERIFIED_FACT
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @model_validator(mode="before")
    @classmethod
    def sync_observation_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        # Ensure evidence_id and source_id are in sync
        if "evidence_id" not in data or data["evidence_id"] is None:
            if "source_id" in data and data["source_id"] is not None:
                data["evidence_id"] = data["source_id"]
            else:
                data["evidence_id"] = uuid4()
        if "source_id" not in data or data["source_id"] is None:
            data["source_id"] = data["evidence_id"]

        # Ensure extracted_text_or_value and observed_value are in sync
        if "observed_value" in data and ("extracted_text_or_value" not in data or not data["extracted_text_or_value"]):
            data["extracted_text_or_value"] = str(data["observed_value"])
        elif "extracted_text_or_value" in data and ("observed_value" not in data or not data["observed_value"]):
            data["observed_value"] = str(data["extracted_text_or_value"])

        # Ensure numeric_value and normalized_value are in sync
        if "numeric_value" in data and data["numeric_value"] is not None and "normalized_value" not in data:
            data["normalized_value"] = float(data["numeric_value"])
        elif "normalized_value" in data and data["normalized_value"] is not None and "numeric_value" not in data:
            data["numeric_value"] = float(data["normalized_value"])

        return data


class EvidenceClaim(BaseModel):
    """Synthesized scientific statement or hypothesis backed by supporting and contradicting observations."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    claim_text: str
    claim_type: ClaimType = ClaimType.EFFICACY
    polarity: EvidencePolarity = EvidencePolarity.SUPPORTING
    epistemic_status: ScientificEvidenceState = ScientificEvidenceState.VERIFIED_FACT
    supporting_observation_ids: list[UUID] = Field(default_factory=list)
    contradicting_observation_ids: list[UUID] = Field(default_factory=list)
    synthesis_confidence: float = Field(ge=0.0, le=1.0, default=0.90)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Evidence(BaseModel):
    """
    Aggregate Evidence record encapsulating source provenance, quality,
    citations, extractions, observations, and claims.
    Captures all 16 evidence requirements:
    source_type, source_id, title, authors, organization, publication_date,
    retrieval_date, study_type, phase, species, model, sample_size,
    peer_reviewed / peer_review_status, prospective_or_retrospective,
    quality, confidence.
    """
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    source_type: SourceType = SourceType.PUBLICATION
    source_id: str = ""
    title: str = ""
    authors: list[str] = Field(default_factory=list)
    organization: str = ""
    publication_date: date | None = None
    retrieval_date: date | None = None
    url_reference: str = ""
    study_type: str = "interventional_trial"
    phase: str | None = None
    species: str | None = "Human"
    model: str | None = None
    sample_size: int | None = None
    peer_reviewed: bool = True
    peer_review_status: str | None = None
    prospective_or_retrospective: ProspectiveOrRetrospective = ProspectiveOrRetrospective.NOT_APPLICABLE
    quality_score: float = Field(ge=0.0, le=100.0, default=85.0)
    confidence: float = Field(ge=0.0, le=1.0, default=0.90)
    temporal_validity: EvidenceTemporalScope | None = None
    quality: EvidenceQuality | None = None
    confidence_details: EvidenceConfidence | None = None
    citation: EvidenceCitation | None = None
    extractions: list[EvidenceExtraction] = Field(default_factory=list)
    observations: list[EvidenceObservation] = Field(default_factory=list)
    claims: list[EvidenceClaim] = Field(default_factory=list)

    # Legacy & relational foreign keys for backwards compatibility
    publication_id: UUID | None = None
    trial_id: UUID | None = None
    evidence_type: str = "literature"
    source_ref: str = ""
    publication_year: int = 2024
    as_of_date: date | None = None
    polarity: EvidencePolarity = EvidencePolarity.SUPPORTING
    is_verified: bool = True
    excerpt: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @model_validator(mode="before")
    @classmethod
    def sync_evidence_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        if "publication_date" in data and data["publication_date"] is not None:
            pub_date = data["publication_date"]
            if hasattr(pub_date, "year"):
                data.setdefault("publication_year", pub_date.year)
                data.setdefault("as_of_date", pub_date)
        elif "as_of_date" in data and data["as_of_date"] is not None:
            data.setdefault("publication_date", data["as_of_date"])
            if hasattr(data["as_of_date"], "year"):
                data.setdefault("publication_year", data["as_of_date"].year)
        if "title" in data and data["title"] and not data.get("excerpt"):
            data["excerpt"] = data["title"]
        elif "excerpt" in data and data["excerpt"] and not data.get("title"):
            data["title"] = data["excerpt"]
        if "source_id" in data and data["source_id"] and not data.get("source_ref"):
            data["source_ref"] = data["source_id"]
        elif "source_ref" in data and data["source_ref"] and not data.get("source_id"):
            data["source_id"] = data["source_ref"]
        if data.get("peer_review_status"):
            data.setdefault("peer_reviewed", data["peer_review_status"] == "peer_reviewed")
        elif "peer_reviewed" in data:
            data.setdefault("peer_review_status", "peer_reviewed" if data["peer_reviewed"] else "not_peer_reviewed")
        if "citation" in data and isinstance(data["citation"], str):
            citation_str = data["citation"]
            data["citation"] = {
                "source_id": data.get("id") or uuid4(),
                "formatted_citation": citation_str,
                "short_citation": citation_str[:50],
            }
        return data


# ==============================================================================
# 10. PreclinicalResult
# ==============================================================================


class PreclinicalResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    assay_type: str = "biochemical_kinase"
    target_id: UUID | None = None
    cell_line: str | None = None
    ic50_nm: float | None = None
    ec50_nm: float | None = None
    tumor_growth_inhibition_pct: float | None = None
    is_wt_sparing: bool | None = None


# ==============================================================================
# 11. SafetyObservation & CNSObservation
# ==============================================================================

class SafetyObservation(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    adverse_event_name: str
    grade_all_rate: float | None = None
    grade_3_plus_rate: float | None = None
    dose_limiting_toxicity: bool = False
    discontinuation_rate: float | None = None
    therapeutic_index_rating: str | None = "favorable"


class CNSObservation(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    brain_to_plasma_ratio: float | None = None
    csf_penetration_verified: bool = False
    intracranial_orr: float | None = None
    intracranial_pfs_months: float | None = None
    leptomeningeal_activity: bool = False
    cns_score: int = Field(default=50, ge=0, le=100)


# ==============================================================================
# 12. PatientPopulation, ResistanceMechanism, Combination
# ==============================================================================

class PatientPopulation(Population):
    """Subclass of Population for indication/biomarker disease-level patient cohorts."""


class ResistanceMechanism(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID | None = None
    target_id: UUID | None = None
    gene_id: UUID | None = None
    mutation_id: UUID | None = None
    pathway_id: UUID | None = None
    name: str  # e.g., 'ESR1 Y537S gatekeeper mutation', 'HER2 T798I gatekeeper', 'PI3K pathway activation', 'MET amplification'
    impact_level: str = "High"  # High, Moderate, Low
    is_predicted: bool = False
    mechanism_type: str = "on_target_mutation"  # on_target_mutation, bypass_pathway, histological_transformation, efflux_pump, target_loss
    mechanism_description: str
    counteracting_combination_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Combination(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    primary_asset_id: UUID | None = None
    partner_name: str
    partner_asset_id: UUID | None = None
    target_ids: list[UUID] = Field(default_factory=list)
    pathway_ids: list[UUID] = Field(default_factory=list)
    synergy_type: str  # e.g., 'Endocrine + CDK4/6 synergy', 'Dual HER2 block', 'Vertical pathway inhibition', 'Synthetic lethality'
    rationale: str
    clinical_status: str  # e.g., 'Phase 1b', 'Phase 3', 'Standard of Care', 'Preclinical'
    addressed_resistance_mechanism_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 13. Patent, LicenseEvent, Partnership, RegulatoryEvent
# ==============================================================================

class Patent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    patent_number: str
    title: str
    assignee_company_id: UUID | None = None
    priority_date: date | None = None
    filing_date: date | None = None
    grant_date: date | None = None
    expiration_date: date | None = None
    status: str = "granted"


class LicenseEvent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    licensor_company_id: UUID
    licensee_company_id: UUID
    event_type: str = "exclusive_license"
    territory: str = "Global"
    effective_date: date
    disclosed_upfront_usd: int | None = None
    disclosed_milestones_usd: int | None = None


class Partnership(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    partner_company_id: UUID
    scope: str
    start_date: date
    status: str = "active"


class RegulatoryEvent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    authority: RegulatoryAuthority = RegulatoryAuthority.FDA
    event_type: RegulatoryEventType = RegulatoryEventType.FAST_TRACK
    indication_id: UUID | None = None
    event_date: date
    dossier_notes: str | None = None


# ==============================================================================
# 14. CommercialObservation & CompetitiveAsset
# ==============================================================================

class CommercialObservation(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    estimated_peak_sales_usd: int | None = None
    addressable_market_usd: int | None = None
    target_patient_annual_count: int | None = None
    pricing_strategy: str | None = None
    market_exclusivity_expiry: date | None = None


class CompetitiveAsset(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    target_asset_id: UUID
    competitor_asset_id: UUID
    competitive_relationship: str = "direct_benchmark"
    differentiating_advantage: str


# ==============================================================================
# 15. Decision, Recommendation, Score, ScoreComponent, Prediction
# ==============================================================================

class Decision(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    organization_id: UUID | None = None
    user_id: UUID | None = None
    action: StrategicAction = StrategicAction.PURSUE
    is_human_override: bool = False
    ai_suggested_action: StrategicAction = StrategicAction.PURSUE
    clinical_justification: str
    decision_timestamp: datetime = Field(default_factory=datetime.utcnow)
    checklist: dict[str, bool] = Field(default_factory=dict)


class Recommendation(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    action: StrategicAction = StrategicAction.PURSUE
    confidence: float = Field(ge=0.0, le=100.0)
    rationale: str
    badge_text: str
    model_version: str = "Model v0.1"


class ScoreComponent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    score_id: UUID
    component_name: str
    weight: float
    raw_value: float
    weighted_value: float


class Score(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    score_type: str = "development_potential"
    numeric_score: float = Field(ge=0.0, le=100.0)
    confidence_interval_low: float | None = None
    confidence_interval_high: float | None = None
    model_lineage: str = "Calibrated Multi-Attribute Engine"
    components: list[ScoreComponent] = Field(default_factory=list)


class Prediction(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    transition_stage: str
    predicted_probability: float = Field(ge=0.0, le=1.0)
    model_version: str = "Model v0.1"
    calibration_data: str | None = None


# ==============================================================================
# 16. BacktestSnapshot & AuditEvent
# ==============================================================================

class BacktestSnapshot(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    asset_id: UUID
    cutoff_date: date
    predicted_action: StrategicAction
    predicted_dps: float
    eligible_evidence_count: int
    suppressed_future_evidence_count: int
    ground_truth_outcome: str
    prediction_accuracy: str
    anti_leakage_audit_passed: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AuditEvent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(default_factory=uuid4)
    event_type: AuditEventType
    entity_id: UUID
    entity_type: str
    actor_id: UUID | None = None
    actor_name: str
    summary: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ==============================================================================
# 17. Core Asset Aggregate
# ==============================================================================

class Asset(BaseModel):
    """Core Canonical Asset aggregate maintaining complete multi-dimensional lifecycle data."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    preferred_name: str
    canonical_slug: str = ""

    # 17 Core Canonical Domain Properties
    development_code: str = ""
    generic_name: str | None = None
    former_names: list[str] = Field(default_factory=list)
    aliases: list[AssetAlias] = Field(default_factory=list)
    company_codes: list[str] = Field(default_factory=list)
    target: str = ""
    modality: ModalityCode = ModalityCode.SMALL_MOLECULE
    mechanism: str | None = None
    indication: str | None = None
    disease: str | None = None
    cancer_subtype: str | None = None
    biomarker: str | None = None
    stage: DevelopmentStage = DevelopmentStage.PHASE_II
    owner: str | None = None
    developer: str | None = None
    sponsor: str | None = None
    originator: str | None = None

    # Identity Set and Relationship Graph
    identity: AssetIdentity | None = None
    relationships: list[AssetRelationship] = Field(default_factory=list)

    # Legacy & Relational Foreign Keys / Backwards Compatibility
    modality_id: UUID | None = None
    modality_code: ModalityCode = ModalityCode.SMALL_MOLECULE
    primary_target_id: UUID | None = None
    primary_target_symbol: str = ""
    primary_moa_id: UUID | None = None
    primary_moa_name: str | None = None

    owner_company_id: UUID | None = None
    owner_company_name: str = ""
    developer_company_id: UUID | None = None
    developer_company_name: str | None = None
    sponsor_id: UUID | None = None

    current_development_stage: DevelopmentStage = DevelopmentStage.PHASE_II
    status_label: str = "Investigational"
    primary_indication_id: UUID | None = None
    primary_indication_name: str = ""

    is_deprecated: bool = False
    merged_into_asset_id: UUID | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relational sub-collections supported directly on Asset aggregate
    development_codes: list[AssetDevelopmentCode] = Field(default_factory=list)
    targets: list[Target] = Field(default_factory=list)
    indications: list[Indication] = Field(default_factory=list)
    trials: list[Trial] = Field(default_factory=list)
    publications: list[Publication] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    outcomes: list[ClinicalOutcome] = Field(default_factory=list)
    adverse_events: list[AdverseEvent] = Field(default_factory=list)
    patient_populations: list[Population] = Field(default_factory=list)
    patents: list[Patent] = Field(default_factory=list)
    partnerships: list[Partnership] = Field(default_factory=list)
    regulatory_events: list[RegulatoryEvent] = Field(default_factory=list)
    ownership_transfers: list[AssetOwnershipTransfer] = Field(default_factory=list)

    @field_validator("canonical_slug", mode="before")
    @classmethod
    def set_canonical_slug(cls, v: str, info: Any) -> str:
        if not v and "preferred_name" in info.data:
            return re.sub(r"[^a-z0-9]+", "-", info.data["preferred_name"].lower()).strip("-")
        return v or ""

    @model_validator(mode="before")
    @classmethod
    def sync_canonical_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        # Target synchronization
        if "target" in data and "primary_target_symbol" not in data:
            data["primary_target_symbol"] = data["target"]
        elif "primary_target_symbol" in data and "target" not in data:
            data["target"] = data["primary_target_symbol"]

        # Modality synchronization
        if "modality" in data and "modality_code" not in data:
            data["modality_code"] = data["modality"]
        elif "modality_code" in data and "modality" not in data:
            data["modality"] = data["modality_code"]

        # Stage synchronization
        if "stage" in data and "current_development_stage" not in data:
            data["current_development_stage"] = data["stage"]
        elif "current_development_stage" in data and "stage" not in data:
            data["stage"] = data["current_development_stage"]

        # Owner synchronization
        if "owner" in data and "owner_company_name" not in data:
            data["owner_company_name"] = data["owner"] or ""
        elif "owner_company_name" in data and "owner" not in data:
            data["owner"] = data["owner_company_name"]

        # Developer synchronization
        if "developer" in data and "developer_company_name" not in data:
            data["developer_company_name"] = data["developer"]
        elif "developer_company_name" in data and "developer" not in data:
            data["developer"] = data["developer_company_name"]

        # Indication synchronization
        if "indication" in data and "primary_indication_name" not in data:
            data["primary_indication_name"] = data["indication"] or ""
        elif "primary_indication_name" in data and "indication" not in data:
            data["indication"] = data["primary_indication_name"]

        # Mechanism synchronization
        if "mechanism" in data and "primary_moa_name" not in data:
            data["primary_moa_name"] = data["mechanism"]
        elif "primary_moa_name" in data and "mechanism" not in data:
            data["mechanism"] = data["primary_moa_name"]

        return data

    @model_validator(mode="after")
    def populate_identity_and_relationships(self) -> Asset:
        # 1. Sync development_code
        if self.development_code:
            existing_codes = {normalize_key(dc.code) for dc in self.development_codes}
            if normalize_key(self.development_code) not in existing_codes:
                self.development_codes.insert(
                    0,
                    AssetDevelopmentCode(
                        asset_id=self.id,
                        code=self.development_code,
                        is_primary=True,
                    ),
                )
        elif self.development_codes:
            self.development_code = self.development_codes[0].code

        # 2. Sync generic_name into aliases
        if self.generic_name:
            existing_aliases = {normalize_key(a.alias) for a in self.aliases}
            if normalize_key(self.generic_name) not in existing_aliases:
                self.aliases.append(
                    AssetAlias(
                        asset_id=self.id,
                        alias=self.generic_name,
                        alias_type=AliasType.GENERIC_NAME,
                        is_primary_for_type=True,
                    )
                )

        # 3. Sync former_names into aliases
        for fn in self.former_names:
            if fn:
                existing_aliases = {normalize_key(a.alias) for a in self.aliases}
                if normalize_key(fn) not in existing_aliases:
                    self.aliases.append(
                        AssetAlias(
                            asset_id=self.id,
                            alias=fn,
                            alias_type=AliasType.FORMER_NAME,
                        )
                    )

        # 4. Sync company_codes into aliases
        for cc in self.company_codes:
            if cc:
                existing_aliases = {normalize_key(a.alias) for a in self.aliases}
                if normalize_key(cc) not in existing_aliases:
                    self.aliases.append(
                        AssetAlias(
                            asset_id=self.id,
                            alias=cc,
                            alias_type=AliasType.COMPANY_CODE,
                            confidence=0.98,
                        )
                    )

        # 5. Build identity if not provided
        if self.identity is None:
            self.identity = AssetIdentity(
                asset_id=self.id,
                preferred_name=self.preferred_name,
                generic_name=self.generic_name,
                development_code=self.development_code,
                former_names=list(self.former_names),
                company_codes=list(self.company_codes),
                aliases=list(self.aliases),
            )

        # 6. Auto-construct default semantic relationships if empty
        if not self.relationships:
            self.build_default_relationships()

        return self

    def build_default_relationships(self) -> list[AssetRelationship]:
        """Constructs directional semantic relationship edges for the asset."""
        rels: list[AssetRelationship] = []

        if self.target:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.TARGETS,
                    object_entity_type="target",
                    object_entity_name=self.target,
                )
            )

        if self.modality:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.HAS_MODALITY,
                    object_entity_type="modality",
                    object_entity_name=str(self.modality.value),
                )
            )

        if self.mechanism:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.ACTS_VIA_MECHANISM,
                    object_entity_type="mechanism",
                    object_entity_name=self.mechanism,
                )
            )

        if self.indication:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.INDICATED_FOR,
                    object_entity_type="indication",
                    object_entity_name=self.indication,
                )
            )

        if self.disease:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.ASSOCIATED_WITH_DISEASE,
                    object_entity_type="disease",
                    object_entity_name=self.disease,
                )
            )

        if self.cancer_subtype:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.SUBTYPE_CLASSIFIED,
                    object_entity_type="cancer_subtype",
                    object_entity_name=self.cancer_subtype,
                )
            )

        if self.biomarker:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.STRATIFIED_BY_BIOMARKER,
                    object_entity_type="biomarker",
                    object_entity_name=self.biomarker,
                )
            )

        if self.stage:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.AT_DEVELOPMENT_STAGE,
                    object_entity_type="stage",
                    object_entity_name=str(self.stage.value),
                )
            )

        if self.owner:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.OWNED_BY,
                    object_entity_type="company",
                    object_entity_name=self.owner,
                )
            )

        if self.developer:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.DEVELOPED_BY,
                    object_entity_type="company",
                    object_entity_name=self.developer,
                )
            )

        if self.sponsor:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.SPONSORED_BY,
                    object_entity_type="company",
                    object_entity_name=self.sponsor,
                )
            )

        if self.originator:
            rels.append(
                AssetRelationship(
                    subject_asset_id=self.id,
                    predicate=AssetRelationshipPredicate.ORIGINATED_BY,
                    object_entity_type="company",
                    object_entity_name=self.originator,
                )
            )

        self.relationships = rels
        return rels

    def get_all_identifiers(self) -> list[str]:
        """Returns all recognized names, codes, former names, and aliases normalized for resolution."""
        identifiers = {normalize_key(self.preferred_name)}
        if self.generic_name:
            identifiers.add(normalize_key(self.generic_name))
        if self.development_code:
            identifiers.add(normalize_key(self.development_code))
        for dev in self.development_codes:
            if dev.code:
                identifiers.add(normalize_key(dev.code))
        for fn in self.former_names:
            if fn:
                identifiers.add(normalize_key(fn))
        for cc in self.company_codes:
            if cc:
                identifiers.add(normalize_key(cc))
        for alias in self.aliases:
            if alias.alias:
                identifiers.add(normalize_key(alias.alias))
        if self.identity:
            for token in self.identity.normalized_tokens:
                identifiers.add(token)
        return list(identifiers - {""})

    def has_code_or_alias(self, query: str) -> bool:
        """Check if asset matches a given raw string query under normalization."""
        norm_q = normalize_key(query)
        return bool(norm_q and norm_q in self.get_all_identifiers())
