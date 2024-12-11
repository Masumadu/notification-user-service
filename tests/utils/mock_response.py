class MockSideEffects:
    status_code = 200
    json = None

    # noinspection PyMethodMayBeStatic
    def mock_decode_token(self, id: str):
        return {"id": id, "preferred_username": id}

    # noinspection PyMethodMayBeStatic
    def random_choices(self, *args, **kwargs):
        return "123456"
