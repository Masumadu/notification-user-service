class MockSideEffects:
    status_code = 200
    json = None

    # noinspection PyMethodMayBeStatic
    def mock_decode_token(self, id: str):
        return {"id": id, "preferred_username": id}
