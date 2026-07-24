FAKE_USERS = {
    "talish": {
        "username": "talish",
        "password": "test123",
        "role": "admin",
        "customer_id": "fa83cbbb-dbc8-45a7-ab3e-65e9c4ed353c",
    }
}

def get_user(username: str):
    return FAKE_USERS.get(username)