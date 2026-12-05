import os
import secrets
import sys

from graft_pypi_nexus_feasibility_fg99v4.graft_config import GraftConfig
from graft_pypi_nexus_feasibility_fg99v4.receiver import NexusReceiver


def main():
    GraftConfig.host = "ws://127.0.0.1:18740/ws"
    challenge = secrets.token_urlsafe(32)
    expected = os.environ["NEXUS_PROVIDER_ID"]
    result = NexusReceiver.probe_provider(os.environ["NEXUS_PROVIDER_TOKEN"], challenge)
    if result.challenge != challenge or result.provider_id != expected:
        raise ValueError("Provider proof mismatch")
    print("Provider identity and challenge verified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Provider proof failed ({type(error).__name__}).")
