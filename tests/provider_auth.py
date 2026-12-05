"""Live rejection tests. Run in the generated caller environment."""
import os
import sys

from graft_pypi_nexus_feasibility_fg99v4.graft_config import GraftConfig
from graft_pypi_nexus_feasibility_fg99v4.receiver import NexusReceiver

GraftConfig.host = "ws://127.0.0.1:18740/ws"
tokens = ["", "incorrect", os.environ["NEXUS_USER_TOKEN"]]
if os.environ.get("NEXUS_PROOF_STATE") == "expired":
    tokens.append(os.environ["NEXUS_PROVIDER_TOKEN"])
for token in tokens:
    try:
        NexusReceiver.probe_provider(token, "negative-test")
    except Exception as error:
        if "Unauthorized" not in str(error):
            sys.exit("Expected an authorization rejection from the receiver")
    else:
        sys.exit("The receiver accepted an invalid credential")
print(f"Verified {len(tokens)} remote authorization rejections.")
