#!/usr/bin/env python3
"""
Smoke tests for core API endpoints.

This module provides basic functionality tests for:
- /health endpoint
- /info endpoint  
- /weather/current endpoint (optional)

Usage:
    python -m tests.test_health
"""

import asyncio
import httpx
import sys
from typing import Dict, Any, Optional


class APITester:
    """Test client for weather app API endpoints."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the API tester.
        
        Args:
            base_url: Base URL for the API server
        """
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def test_health_endpoint(self) -> bool:
        """
        Test the /health endpoint.
        
        Returns:
            True if test passes, False otherwise
        """
        try:
            print("🔍 Testing /health endpoint...")
            response = await self.client.get(f"{self.base_url}/health")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("ok") is True:
                    print("✅ /health endpoint: PASSED")
                    return True
                else:
                    print(f"❌ /health endpoint: FAILED - Unexpected response: {data}")
                    return False
            else:
                print(f"❌ /health endpoint: FAILED - Status code: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ /health endpoint: FAILED - Exception: {e}")
            return False
    
    async def test_info_endpoint(self) -> bool:
        """
        Test the /info endpoint.
        
        Returns:
            True if test passes, False otherwise
        """
        try:
            print("🔍 Testing /info endpoint...")
            response = await self.client.get(f"{self.base_url}/info")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["author", "pm_accelerator", "notes"]
                
                if all(field in data for field in required_fields):
                    print("✅ /info endpoint: PASSED")
                    print(f"   Author: {data['author']}")
                    print(f"   PM Accelerator: {data['pm_accelerator']}")
                    print(f"   Notes: {data['notes']}")
                    return True
                else:
                    missing_fields = [field for field in required_fields if field not in data]
                    print(f"❌ /info endpoint: FAILED - Missing fields: {missing_fields}")
                    return False
            else:
                print(f"❌ /info endpoint: FAILED - Status code: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ /info endpoint: FAILED - Exception: {e}")
            return False
    
    async def test_weather_current_endpoint(self, lat: float = 51.5074, lon: float = -0.1278) -> bool:
        """
        Test the /weather/current endpoint with fixed coordinates.
        
        Args:
            lat: Latitude for testing (default: London)
            lon: Longitude for testing (default: London)
            
        Returns:
            True if test passes, False otherwise
        """
        try:
            print(f"🔍 Testing /weather/current endpoint (lat={lat}, lon={lon})...")
            response = await self.client.get(
                f"{self.base_url}/weather/current",
                params={"lat": lat, "lon": lon}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for required top-level keys
                if "location" in data and "weather" in data:
                    weather_data = data["weather"]
                    
                    # Check for weather data structure
                    if "current" in weather_data and "daily" in weather_data:
                        current = weather_data["current"]
                        daily = weather_data["daily"]
                        
                        # Basic validation of current weather
                        if isinstance(current, dict) and isinstance(daily, list):
                            print("✅ /weather/current endpoint: PASSED")
                            print(f"   Location: {data['location'].get('name', 'Unknown')}")
                            print(f"   Current temp: {current.get('temperature', 'N/A')}°C")
                            print(f"   Daily forecasts: {len(daily)} days")
                            return True
                        else:
                            print(f"❌ /weather/current endpoint: FAILED - Invalid weather data structure")
                            return False
                    else:
                        print(f"❌ /weather/current endpoint: FAILED - Missing weather keys")
                        return False
                else:
                    print(f"❌ /weather/current endpoint: FAILED - Missing location or weather keys")
                    return False
            else:
                print(f"❌ /weather/current endpoint: FAILED - Status code: {response.status_code}")
                if response.status_code == 400:
                    try:
                        error_data = response.json()
                        print(f"   Error detail: {error_data.get('detail', 'Unknown error')}")
                    except:
                        pass
                return False
                
        except Exception as e:
            print(f"❌ /weather/current endpoint: FAILED - Exception: {e}")
            return False
    
    async def run_all_tests(self) -> Dict[str, bool]:
        """
        Run all smoke tests.
        
        Returns:
            Dictionary with test results
        """
        print("🚀 Starting API smoke tests...")
        print(f"   Base URL: {self.base_url}")
        print("-" * 50)
        
        results = {}
        
        # Run core tests
        results["health"] = await self.test_health_endpoint()
        results["info"] = await self.test_info_endpoint()
        
        # Optional weather test
        results["weather"] = await self.test_weather_current_endpoint()
        
        # Summary
        print("-" * 50)
        print("📊 Test Results Summary:")
        for test_name, passed in results.items():
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"   {test_name}: {status}")
        
        all_passed = all(results.values())
        print(f"\n🎯 Overall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
        
        return results
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


async def main():
    """Main function to run the smoke tests."""
    # Check if server URL is provided as command line argument
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    tester = APITester(base_url)
    
    try:
        results = await tester.run_all_tests()
        
        # Exit with appropriate code
        if all(results.values()):
            print("\n🎉 All smoke tests completed successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  Some tests failed. Please check the server and try again.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())
