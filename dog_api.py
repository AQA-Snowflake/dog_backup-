import requests
from typing import Dict, List, Optional, Tuple


class DogAPI:
    """Класс для взаимодействия с публичным API dog.ceo."""

    BASE_URL = "https://dog.ceo/api"

    def get_all_breeds(self) -> Dict[str, List[str]]:
        """
        Получить все породы собак и их под-породы.

        Returns:
            Словарь вида {порода: [список под-пород]}
        """
        response = requests.get(f"{self.BASE_URL}/breeds/list/all")
        response.raise_for_status()
        data = response.json()
        return data.get("message", {})

    def get_sub_breeds(self, breed: str) -> List[str]:
        """
        Получить список под-пород для указанной породы.

        Args:
            breed: Название породы

        Returns:
            Список под-пород
        """
        response = requests.get(f"{self.BASE_URL}/breed/{breed}/list")
        response.raise_for_status()
        data = response.json()
        return data.get("message", [])

    def get_random_image_url(self, breed: str, sub_breed: Optional[str] = None) -> str:
        """
        Получить URL случайного изображения для породы (или же его под-породы).

        Args:
            breed: Название породы собаки
            sub_breed: Название под-породы собаки (опционально)

        Returns:
            URL изображения
        """
        if sub_breed:
            endpoint = f"{self.BASE_URL}/breed/{breed}/{sub_breed}/images/random"
        else:
            endpoint = f"{self.BASE_URL}/breed/{breed}/images/random"

        response = requests.get(endpoint)
        response.raise_for_status()
        data = response.json()
        return data.get("message", "")

    def download_image_content(self, url: str) -> bytes:
        """
        Скачать содержимое изображения по URL (без сохранения на диск).

        Args:
            url: URL изображения

        Returns:
            Бинарное содержимое изображения
        """
        response = requests.get(url)
        response.raise_for_status()
        return response.content

    def extract_filename(self, url: str) -> str:
        """Извлечь имя файла из URL."""
        return url.split("/")[-1]