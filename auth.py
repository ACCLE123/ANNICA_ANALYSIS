import os
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds

load_dotenv()

def get_client():
    host = "https://clob.polymarket.com"
    chain_id = 137  # Polygon mainnet
    
    # Initialize basic client for L1 methods
    client = ClobClient(
        host=host,
        chain_id=chain_id,
        key=os.getenv("PRIVATE_KEY")
    )
    
    # Derive credentials (this is deterministic based on the private key)
    creds = client.create_or_derive_api_creds()
    
    # Re-initialize client with full credentials for L2 methods
    client = ClobClient(
        host=host,
        chain_id=chain_id,
        key=os.getenv("PRIVATE_KEY"),
        creds=creds,
        signature_type=int(os.getenv("SIGNATURE_TYPE", "2")),
        funder=os.getenv("FUNDER")
    )
    return client

if __name__ == "__main__":
    client = get_client()
    print("Client initialized successfully.")
    print(f"Address: {os.getenv('PUBLIC_KEY')}")
