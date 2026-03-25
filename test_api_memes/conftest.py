import pytest
import allure
import os
import json

from test_api_memes.endpoints.authorize import Authorize
from test_api_memes.endpoints.check_token import CheckToken
from test_api_memes.endpoints.get_all_memes import GetAllMemes
from test_api_memes.endpoints.get_meme_by_id import GetMemeById
from test_api_memes.endpoints.create_meme import CreateMeme
from test_api_memes.endpoints.update_meme_put import UpdateMemePut
from test_api_memes.endpoints.delete_meme import DeleteMeme


@pytest.fixture(scope="session")
def authorize_endpoint():
    return Authorize()


@pytest.fixture(scope="session")
def check_token_endpoint():
    return CheckToken()


@pytest.fixture()
def get_all_memes_endpoint():
    return GetAllMemes()


@pytest.fixture()
def get_meme_by_id_endpoint():
    return GetMemeById()


@pytest.fixture()
def create_meme_endpoint():
    return CreateMeme()


@pytest.fixture()
def update_meme_put_endpoint():
    return UpdateMemePut()


@pytest.fixture()
def delete_meme_endpoint():
    return DeleteMeme()


@pytest.fixture(scope="session")
def auth_token(authorize_endpoint, check_token_endpoint):
    if os.path.exists(".token_cache.json"):
        try:
            with open(".token_cache.json", "r") as token_cache_file:
                cached_data = json.load(token_cache_file)
                cached_token = cached_data.get("token")

                if cached_token:
                    check_token_endpoint.set_token(cached_token)
                    response = check_token_endpoint.check_token_validity(cached_token)

                    if response.status_code == 200:
                        print("Using a cached token")
                        return cached_token

                    else:
                        print("The cached token is invalid")

                else:
                    print("There is no token in the cache file")

        except Exception as e:
            print(f"Cache read error: {e}")
            pass

    else:
        print("Cache file not found")

    print("Creating a new token")
    response = authorize_endpoint.authorize_user("TestUser")
    authorize_endpoint.check_status_code_200()
    new_token = response.json()["token"]

    with open(".token_cache.json", "w") as token_cache_file:
        json.dump({"token": new_token}, token_cache_file)  # type: ignore
    print("New token has been saved to the cache")

    return new_token


@pytest.fixture()
def new_meme(create_meme_endpoint, delete_meme_endpoint, auth_token):
    create_meme_endpoint.set_token(auth_token)
    delete_meme_endpoint.set_token(auth_token)

    meme_data = {
        "text": "no stress, just vibing",
        "url": "https://img.freepik.com/free-vector/"
               "simple-vibing-cat-square-meme_742173-4493.jpg?semt=ais_hybrid&w=740&q=80",
        "tags": ["cat", "glasses"],
        "info": {"colors": ["brown", "white", "black", "grey"]}

    }

    response = create_meme_endpoint.create_new_meme(meme_data)
    meme_id = response.json()["id"]

    with allure.step('Meme creation'):
        print(f"Created meme with ID: {meme_id}")

    yield response

    with allure.step('Meme deletion'):
        delete_meme_endpoint.delete_meme(meme_id)
        print(f'\nDeleting meme with ID: {meme_id}')


@pytest.fixture()
def user_a_meme(create_meme_endpoint, delete_meme_endpoint, authorize_endpoint):
    response_a = authorize_endpoint.authorize_user("UserA")
    token_a = response_a.json()["token"]

    create_meme_endpoint.set_token(token_a)
    meme_data = {
        "text": "UserA's meme",
        "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
        "tags": ["userA"],
        "info": {"colors": ["brown"], "objects": ["cat"]}
    }
    create_response = create_meme_endpoint.create_new_meme(meme_data)
    meme_id = create_response.json()["id"]
    meme_json = create_response.json()

    with allure.step('Meme creation for UserA'):
        print(f"Created meme with ID: {meme_id}")

    yield token_a, meme_json, meme_id

    with allure.step('Meme deletion for UserA'):
        delete_meme_endpoint.set_token(token_a)
        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()
        print(f'\nDeleting meme with ID: {meme_id}')


@pytest.fixture()
def user_b_token(authorize_endpoint):
    response = authorize_endpoint.authorize_user("UserB")
    token = response.json()["token"]
    return token
