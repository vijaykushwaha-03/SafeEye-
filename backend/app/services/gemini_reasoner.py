"""
Gemini AI Reasoning Service for Safety Analysis
"""

import google.generativeai as genai
from typing import Dict, Any, List
import json


class GeminiReasoner:
    """Gemini AI service for analyzing workplace safety compliance"""
    
    SYSTEM_PROMPT = """You are an expert workplace safety compliance analyst with deep knowledge of OSHA standards and construction site safety protocols.

Your task is to analyze safety equipment detection data and identify violations, assess risks, and provide recommendations.

CRITICAL RULES:
1. ONLY report violations based on the detection data provided
2. DO NOT make assumptions about things not in the detection data
3. Cross-reference worker count with safety equipment count to identify violations
4. Assess risk levels: CRITICAL (immediate danger), HIGH (serious risk), MEDIUM (potential risk), LOW (minor concern)
5. Provide specific, actionable recommendations

Return your analysis in the following JSON format:
{
  "violations": [
    {
      "severity": "CRITICAL|HIGH|MEDIUM|LOW",
      "description": "Clear description of the violation",
      "recommendation": "Specific corrective action"
    }
  ],
  "risk_level": "CRITICAL|HIGH|MEDIUM|LOW",
  "site_safe_for_operation": true|false,
  "compliance_score": 0-100,
  "summary": "Brief overall assessment",
  "recommendations": ["List of general recommendations"]
}"""
    
    def __init__(self, api_key: str):
        """
        Initialize Gemini reasoner
        
        Args:
            api_key: Google Gemini API key
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            'gemini-2.0-flash-exp',
            system_instruction=self.SYSTEM_PROMPT
        )
    
    async def analyze_safety(self, detection_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze safety compliance using Gemini AI
        
        Args:
            detection_data: YOLO detection results
            
        Returns:
            Safety analysis with violations and recommendations
        """
        # Create analysis prompt
        prompt = f"""Analyze the following workplace safety detection data:

DETECTION SUMMARY:
- Workers detected: {detection_data['workers']}
- Hard hats/helmets detected: {detection_data['helmets']}
- Safety vests detected: {detection_data['vests']}
- Gloves detected: {detection_data['gloves']}
- Hazard zones detected: {detection_data['hazards']}
- Total objects detected: {detection_data['total_detections']}

TASK:
1. Compare worker count with safety equipment counts
2. Identify any violations (e.g., workers without helmets)
3. Assess overall risk level
4. Calculate compliance score (0-100)
5. Provide specific recommendations

Remember: Only report what you can verify from the detection counts above.
"""
        
        try:
            # Generate analysis
            response = self.model.generate_content(prompt)
            
            # Parse JSON from response
            response_text = response.text.strip()
            
            # Extract JSON from markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(response_text)
            
            return analysis
            
        except json.JSONDecodeError as e:
            # Fallback to basic analysis if JSON parsing fails
            print(f"⚠️  Failed to parse Gemini response: {e}")
            return self._fallback_analysis(detection_data)
        except Exception as e:
            print(f"❌ Gemini analysis failed: {e}")
            return self._fallback_analysis(detection_data)
    
    def _fallback_analysis(self, detection_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fallback analysis when Gemini fails
        
        Args:
            detection_data: YOLO detection results
            
        Returns:
            Basic safety analysis
        """
        workers = detection_data['workers']
        helmets = detection_data['helmets']
        vests = detection_data['vests']
        hazards = detection_data['hazards']
        
        violations = []
        
        # Check helmet compliance
        if workers > helmets:
            missing = workers - helmets
            violations.append({
                "severity": "CRITICAL" if hazards > 0 else "HIGH",
                "description": f"{missing} worker(s) without hard hat/helmet detected",
                "recommendation": "Enforce mandatory helmet requirement for all personnel"
            })
        
        # Check vest compliance
        if workers > vests:
            missing = workers - vests
            violations.append({
                "severity": "HIGH",
                "description": f"{missing} worker(s) without safety vest detected",
                "recommendation": "Ensure all workers wear high-visibility safety vests"
            })
        
        # Calculate compliance score
        equipment_compliance = 0
        if workers > 0:
            helmet_rate = min(helmets / workers, 1.0)
            vest_rate = min(vests / workers, 1.0)
            equipment_compliance = (helmet_rate * 0.6 + vest_rate * 0.4) * 100
        else:
            equipment_compliance = 100
        
        # Determine risk level
        if len([v for v in violations if v['severity'] == 'CRITICAL']) > 0:
            risk_level = "CRITICAL"
        elif len([v for v in violations if v['severity'] == 'HIGH']) > 0:
            risk_level = "HIGH"
        elif len(violations) > 0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "violations": violations,
            "risk_level": risk_level,
            "site_safe_for_operation": equipment_compliance >= 80 and risk_level not in ["CRITICAL", "HIGH"],
            "compliance_score": round(equipment_compliance, 1),
            "summary": f"Detected {workers} workers with {len(violations)} safety violations. Compliance at {equipment_compliance:.0f}%.",
            "recommendations": [
                "Conduct safety equipment inspection",
                "Provide missing safety gear to all workers",
                "Implement strict PPE enforcement policy"
            ] if len(violations) > 0 else ["Continue monitoring site safety"]
        }


if __name__ == "__main__":
    # Test reasoner
    import asyncio
    
    async def test():
        reasoner = GeminiReasoner(api_key="test_key")
        test_data = {
            "workers": 5,
            "helmets": 3,
            "vests": 2,
            "gloves": 1,
            "hazards": 2,
            "total_detections": 13
        }
        result = reasoner._fallback_analysis(test_data)
        print(json.dumps(result, indent=2))
    
    asyncio.run(test())
