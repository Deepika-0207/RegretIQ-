from ai_analysis import analyze_decision

decision = {
    "decision": "Reduce customer support budget by 25%",
    "objective": "Reduce operating expenses",
    "time_horizon": "6 months",
    "current_situation": "Customer support costs are increasing",
    "expected_benefit": "Lower operating costs"
}

historical_memories = [
    {
        "decision": "Reduced customer support staffing",
        "outcome": "Operating costs decreased",
        "additional_information": "Customer retention was not measured",
        "source": "Synthetic demonstration data"
    },
    {
        "decision": "Introduced automated customer support",
        "outcome": "Operating costs decreased",
        "additional_information": "Customer satisfaction was not measured",
        "source": "Synthetic demonstration data"
    }
]

result = analyze_decision(decision, historical_memories)

print("\n========== REGRETLAB ANALYSIS ==========\n")

for key, value in result.items():
    print(f"\n{key.upper()}:\n{value}")
    
print("HISTORICAL EVIDENCE:")
print(result["historical_evidence"])

print("\nSIMILARITIES AND DIFFERENCES:")
print(result["similarities_and_differences"])

print("\nRISKS:")
print(result["risks"])

print("\nSCENARIOS:")
for scenario in result["scenarios"]:
    print("\n", scenario)

print("\nRECOMMENDATION:")
print(result["recommendation"])

print("\nASSUMPTIONS:")
print(result["assumptions"])

print("\nLIMITATIONS:")
print(result["limitations"])

print("\nMISSING INFORMATION:")
print(result["missing_information"])

print("\nCONFIDENCE LEVEL:")
print(result["confidence_level"])

print("\nCONFIDENCE REASON:")
print(result["confidence_reason"])