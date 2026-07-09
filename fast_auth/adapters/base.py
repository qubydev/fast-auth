from abc import ABC, abstractmethod


class BaseAuthAdapter(ABC):
    @abstractmethod
    async def create_user(self, data):
        raise NotImplementedError

    @abstractmethod
    async def login_user(self, data, config):
        raise NotImplementedError

    @abstractmethod
    async def get_user_by_id(self, user_id: str):
        raise NotImplementedError

    @abstractmethod
    async def get_user_by_email(self, email: str):
        raise NotImplementedError
