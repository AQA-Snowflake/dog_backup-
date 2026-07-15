import requests
from typing import Optional


class YandexDisk:
    """Класс для взаимодействия с REST API Яндекс.Диска."""

    BASE_URL = "https://cloud-api.yandex.net/v1/disk"

    def __init__(self, token: str):
        """
        Args:
            token: OAuth-токен Яндекс.Диска
        """
        self.token = token
        self.headers = {"Authorization": f"OAuth {token}"}

    def create_folder(self, path: str) -> bool:
        """
        Создать папку на Диске.

        Args:
            path: Путь к папке (like "/Spaniel")

        Returns:
            True в случае успеха
        """
        url = f"{self.BASE_URL}/resources"
        params = {"path": path}
        response = requests.put(url, headers=self.headers, params=params)

        # 409 — папка уже существует, это не ошибка
        if response.status_code in (201, 409):
            return True
        response.raise_for_status()
        return True

    def get_upload_url(self, path: str) -> str:
        """
        Получить URL для загрузки файла.

        Args:
            path: Путь к файлу на Диске

        Returns:
            URL для PUT-запроса
        """
        url = f"{self.BASE_URL}/resources/upload"
        params = {"path": path, "overwrite": True}
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json().get("href", "")

    def upload_file(self, path: str, content: bytes) -> dict:
        """
        Загрузить файл на Диск (без сохранения локально).

        Args:
            path: Путь к файлу на Диске (например, "/Spaniel/irish_spaniel_123.jpg")
            content: Бинарное содержимое файла

        Returns:
            Информация о загруженном файле (путь, его размер и т.д.)
        """
        upload_url = self.get_upload_url(path)
        response = requests.put(upload_url, data=content)
        response.raise_for_status()

        # Получаем метаданные загруженного файла
        info_url = f"{self.BASE_URL}/resources"
        params = {"path": path}
        info_response = requests.get(info_url, headers=self.headers, params=params)
        info_response.raise_for_status()
        return info_response.json()