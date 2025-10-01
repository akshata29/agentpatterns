"""
Test Runner for Microsoft Agent Framework Orchestration Patterns

This script tests all five orchestration patterns to ensure they work correctly
with the real Microsoft Agent Framework.
"""

import asyncio
import sys
from typing import Dict, Callable

from agent_framework_patterns.sequential.step1_sequential import run_sequential_orchestration
from agent_framework_patterns.concurrent.step2_concurrent import run_concurrent_orchestration
from agent_framework_patterns.group_chat.step3_group_chat import run_group_chat_orchestration
from agent_framework_patterns.handoff.step4_handoff import run_handoff_orchestration
from agent_framework_patterns.magentic.step5_magentic import run_magentic_orchestration


class PatternTester:
    """Test runner for all orchestration patterns."""
    
    def __init__(self):
        self.patterns: Dict[str, Callable] = {
            "sequential": run_sequential_orchestration,
            "concurrent": run_concurrent_orchestration,
            "group_chat": run_group_chat_orchestration,
            "handoff": run_handoff_orchestration,
            "magentic": run_magentic_orchestration,
        }
        
        self.test_inputs = {
            "sequential": "Develop a comprehensive go-to-market strategy for a new AI-powered productivity tool targeting small businesses.",
            "concurrent": "Analyze the pros, cons, and risks of implementing a hybrid work model in a traditional manufacturing company.",
            "group_chat": "Create a detailed project plan for launching a customer loyalty program that increases retention by 25%.",
            "handoff": "I received a defective product and need help with returning it and getting a replacement as soon as possible.",
            "magentic": "Design and implement a company-wide digital transformation initiative including technology stack modernization, employee training, and change management."
        }
    
    async def test_pattern(self, pattern_name: str) -> bool:
        """Test a specific pattern and return success status."""
        if pattern_name not in self.patterns:
            print(f"❌ Unknown pattern: {pattern_name}")
            return False
        
        try:
            print(f"\n{'='*20} TESTING {pattern_name.upper()} PATTERN {'='*20}")
            
            pattern_function = self.patterns[pattern_name]
            test_input = self.test_inputs.get(pattern_name)
            
            if test_input:
                await pattern_function(test_input)
            else:
                await pattern_function()
            
            print(f"✅ {pattern_name.capitalize()} pattern test completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ {pattern_name.capitalize()} pattern test failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    async def test_all_patterns(self) -> Dict[str, bool]:
        """Test all orchestration patterns."""
        print("🚀 Starting comprehensive test of all Agent Framework orchestration patterns...")
        print(f"Testing {len(self.patterns)} patterns with real Microsoft Agent Framework")
        print()
        
        results = {}
        
        for pattern_name in self.patterns.keys():
            success = await self.test_pattern(pattern_name)
            results[pattern_name] = success
            
            # Add delay between tests to avoid rate limiting
            if pattern_name != list(self.patterns.keys())[-1]:
                print("\n⏸️  Waiting 3 seconds before next test...")
                await asyncio.sleep(3)
        
        return results
    
    def print_summary(self, results: Dict[str, bool]) -> None:
        """Print test results summary."""
        print("\n" + "="*80)
        print("TEST RESULTS SUMMARY")
        print("="*80)
        
        successful = sum(results.values())
        total = len(results)
        
        for pattern, success in results.items():
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"{pattern.capitalize():15} : {status}")
        
        print("-" * 40)
        print(f"Overall Success: {successful}/{total} patterns ({successful/total*100:.1f}%)")
        
        if successful == total:
            print("\n🎉 All patterns tested successfully!")
            print("Microsoft Agent Framework orchestration patterns are working correctly.")
        else:
            failed_patterns = [name for name, success in results.items() if not success]
            print(f"\n⚠️  Failed patterns: {', '.join(failed_patterns)}")
            print("Check error messages above for troubleshooting guidance.")
        
        print("="*80)


async def main():
    """Main test execution function."""
    if len(sys.argv) > 1:
        # Test specific pattern
        pattern_name = sys.argv[1].lower()
        tester = PatternTester()
        
        if pattern_name in tester.patterns:
            success = await tester.test_pattern(pattern_name)
            sys.exit(0 if success else 1)
        else:
            print(f"❌ Unknown pattern: {pattern_name}")
            print(f"Available patterns: {', '.join(tester.patterns.keys())}")
            sys.exit(1)
    else:
        # Test all patterns
        tester = PatternTester()
        results = await tester.test_all_patterns()
        tester.print_summary(results)
        
        # Exit with error code if any tests failed
        failed_count = sum(1 for success in results.values() if not success)
        sys.exit(failed_count)


if __name__ == "__main__":
    asyncio.run(main())