from app.opportunity_engine.biology.engine import BiologyIntelligenceEngine
from app.opportunity_engine.cns.engine import CNSIntelligenceEngine


def test_biology_unverified_seed_is_retained_but_not_scored():
    profile = BiologyIntelligenceEngine().evaluate_asset("zongertinib")
    assert any(o.confidence == 0.0 for o in profile.raw_observations)
    assert profile.potency_score == 0.0
    assert profile.selectivity_score == 0.0
    assert profile.dimensions["potency"].score_contribution == 0.0
    assert profile.dimensions["selectivity"].score_contribution == 0.0


def test_cns_unverified_seed_is_retained_but_not_scored():
    profile = CNSIntelligenceEngine().evaluate_asset("zongertinib")
    assert any(o.confidence == 0.0 for o in profile.raw_observations)
    assert "kp_uu" not in profile.normalized_parameters
    assert "brain_plasma_ratio_kp" not in profile.normalized_parameters
    assert profile.cns_exposure_score == 0.0
    # Separate NCT-linked clinical CNS evidence remains admissible.
    assert profile.cns_activity_score > 0.0
