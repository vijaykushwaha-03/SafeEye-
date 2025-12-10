"""
Anti-Hallucination Verification Layer
"""

from typing import Dict, Any, List


class SafetyVerifier:
    """Verification layer to prevent AI hallucinations"""
    
    def verify(self, detection_data: Dict[str, Any], gemini_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verify Gemini's analysis against actual detection data
        
        Args:
            detection_data: YOLO detection results
            gemini_analysis: Gemini AI analysis
            
        Returns:
            Verified and filtered analysis with confidence score
        """
        workers = detection_data['workers']
        helmets = detection_data['helmets']
        vests = detection_data['vests']
        gloves = detection_data['gloves']
        hazards = detection_data['hazards']
        
        verified_violations = []
        filtered_claims = []
        confidence_adjustments = []
        
        # Verify each violation from Gemini
        for violation in gemini_analysis.get('violations', []):
            description = violation['description'].lower()
            
            # Verify helmet violations
            if 'helmet' in description or 'hard hat' in description:
                if workers > helmets:
                    verified_violations.append(violation)
                    confidence_adjustments.append(1.0)
                else:
                    filtered_claims.append({
                        "claim": description,
                        "reason": "Detection data shows sufficient helmets"
                    })
                    confidence_adjustments.append(0.5)
            
            # Verify vest violations
            elif 'vest' in description or 'visibility' in description:
                if workers > vests:
                    verified_violations.append(violation)
                    confidence_adjustments.append(1.0)
                else:
                    filtered_claims.append({
                        "claim": description,
                        "reason": "Detection data shows sufficient vests"
                    })
                    confidence_adjustments.append(0.5)
            
            # Verify glove violations
            elif 'glove' in description:
                if workers > gloves:
                    verified_violations.append(violation)
                    confidence_adjustments.append(1.0)
                else:
                    filtered_claims.append({
                        "claim": description,
                        "reason": "Detection data shows sufficient gloves"
                    })
                    confidence_adjustments.append(0.5)
            
            # Verify hazard-related violations
            elif 'hazard' in description or 'machinery' in description or 'danger' in description:
                if hazards > 0:
                    verified_violations.append(violation)
                    confidence_adjustments.append(1.0)
                else:
                    # Still include but with lower confidence
                    verified_violations.append(violation)
                    confidence_adjustments.append(0.7)
            
            # Generic safety violations (allow with reduced confidence)
            else:
                verified_violations.append(violation)
                confidence_adjustments.append(0.8)
        
        # Calculate confidence score
        base_confidence = 0.9
        
        # Reduce confidence if claims were filtered
        if len(filtered_claims) > 0:
            base_confidence -= (len(filtered_claims) * 0.1)
        
        # Average confidence adjustments
        if confidence_adjustments:
            avg_adjustment = sum(confidence_adjustments) / len(confidence_adjustments)
            final_confidence = base_confidence * avg_adjustment
        else:
            final_confidence = base_confidence
        
        # Ensure confidence is between 0 and 1
        final_confidence = max(0.0, min(1.0, final_confidence))
        
        # Verify compliance score
        verified_compliance_score = gemini_analysis.get('compliance_score', 50)
        
        # Recalculate compliance if it seems off
        if workers > 0:
            actual_helmet_compliance = min(helmets / workers, 1.0)
            actual_vest_compliance = min(vests / workers, 1.0)
            calculated_compliance = (actual_helmet_compliance * 0.6 + actual_vest_compliance * 0.4) * 100
            
            # If Gemini's score differs significantly, adjust
            if abs(verified_compliance_score - calculated_compliance) > 20:
                verified_compliance_score = calculated_compliance
                final_confidence *= 0.9
        
        # Build verified result
        verified_result = {
            "violations": verified_violations,
            "filtered_claims": filtered_claims,
            "compliance_score": round(verified_compliance_score, 1),
            "risk_level": gemini_analysis.get('risk_level', 'MEDIUM'),
            "site_safe_for_operation": gemini_analysis.get('site_safe_for_operation', True),
            "summary": gemini_analysis.get('summary', 'Analysis complete'),
            "recommendations": gemini_analysis.get('recommendations', []),
            "confidence_score": round(final_confidence, 2),
            "verification_notes": {
                "total_violations_reported": len(gemini_analysis.get('violations', [])),
                "verified_violations": len(verified_violations),
                "filtered_violations": len(filtered_claims),
                "confidence_adjustments_applied": len(filtered_claims) > 0
            }
        }
        
        return verified_result
    
    def cross_check(self, detection_data: Dict[str, Any], analysis: Dict[str, Any]) -> bool:
        """
        Quick cross-check to ensure analysis matches detection data
        
        Args:
            detection_data: YOLO detection results
            analysis: Safety analysis
            
        Returns:
            True if analysis passes validation
        """
        workers = detection_data['workers']
        helmets = detection_data['helmets']
        
        # Example: If analysis claims "all workers have helmets" but helmets < workers
        violations = analysis.get('violations', [])
        
        # Check for logical consistency
        helmet_violations = [v for v in violations if 'helmet' in v['description'].lower()]
        
        if len(helmet_violations) > 0 and workers <= helmets:
            return False
        
        if len(helmet_violations) == 0 and workers > helmets:
            return False
        
        return True


if __name__ == "__main__":
    # Test verifier
    verifier = SafetyVerifier()
    
    test_detection = {
        "workers": 5,
        "helmets": 3,
        "vests": 2,
        "gloves": 1,
        "hazards": 2
    }
    
    test_analysis = {
        "violations": [
            {
                "severity": "CRITICAL",
                "description": "2 workers without helmet near machinery",
                "recommendation": "Enforce helmet requirement"
            },
            {
                "severity": "HIGH",
                "description": "3 workers missing safety vests",
                "recommendation": "Distribute vests to all personnel"
            }
        ],
        "compliance_score": 60,
        "risk_level": "HIGH",
        "site_safe_for_operation": False,
        "summary": "Multiple violations detected",
        "recommendations": ["Enforce PPE policy"]
    }
    
    result = verifier.verify(test_detection, test_analysis)
    
    import json
    print(json.dumps(result, indent=2))
