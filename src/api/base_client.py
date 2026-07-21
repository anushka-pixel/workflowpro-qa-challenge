import requests

class BaseAPIClient:
    """Base REST API client handling session persistence, tokens, and tenant routing."""
    def __init__(self, base_url: str, token: str, tenant_id: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": tenant_id,
            "Content-Type": "application/json"
        })

    def post(self, endpoint: str, payload: dict, timeout: int = 10):
        response = self.session.post(f"{self.base_url}{endpoint}", json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()

    def get(self, endpoint: str, timeout: int = 10):
        return self.session.get(f"{self.base_url}{endpoint}", timeout=timeout)

    def delete(self, endpoint: str, timeout: int = 10):
        return self.session.delete(f"{self.base_url}{endpoint}", timeout=timeout)
