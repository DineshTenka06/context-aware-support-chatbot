"""Quick runner for demo scenarios"""

from interactive_demo import run_predefined_scenario, show_features_overview

if __name__ == "__main__":
    print("\nRunning Predefined Scenario Demo...\n")
    run_predefined_scenario()
    
    print("\n\n" + "="*70)
    print("FEATURES OVERVIEW")
    print("="*70)
    show_features_overview()
