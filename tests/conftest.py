import os
from unittest.mock import MagicMock

# Mock google cloud logging client to prevent real logging calls in tests
import google.cloud.logging
google.cloud.logging.Client = MagicMock()

# Mock google.auth.default with safe attributes so it doesn't crash aiohttp
import google.auth
mock_creds = MagicMock()
mock_creds.quota_project_id = None
mock_creds.token = None
mock_creds.valid = False
mock_creds.service_account_email = "dummy@example.com"
mock_creds.signer = None

google.auth.default = MagicMock(return_value=(mock_creds, "dummy-project"))

# Set environment variables
os.environ["GOOGLE_CLOUD_PROJECT"] = "dummy-project"
os.environ["INTEGRATION_TEST"] = "TRUE"

# Mock AdkApp.async_stream_query for integration tests
from vertexai.agent_engines.templates.adk import AdkApp
from google.adk.events.event import Event
from google.genai import types

async def mock_async_stream_query(self, message, user_id, **kwargs):
    yield Event(
        output="Mocked response",
        content=types.Content(role="model", parts=[types.Part.from_text(text="Hello, this is a mocked response for testing.")])
    )

AdkApp.async_stream_query = mock_async_stream_query
