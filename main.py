import json
import os
from datetime import datetime
from dog_api import DogAPI
from yandex_disk import YandexDisk


def main():
    # 1. Ввод данных пользователя
    token = input("Введите OAuth-токен Яндекс.Диска: ").strip()
    if not token:
        print("Ошибка: токен не может быть пустым")
        return

    # 2. Инициализация классов
    dog_api = DogAPI()
    yandex = YandexDisk(token)

    # 3. Получаем породы собак
    print("📡 Получение списка пород...")
    breeds = dog_api.get_all_breeds()
    print(f"Найдено {len(breeds)} пород")

    # 4. Создаём корневую папку (название группы Нетологии)
    group_name = "pyqa-134"
    yandex.create_folder(f"/{group_name}")
    print(f"Папка '/{group_name}' создана (или уже существует)")

    # 5. Результаты для JSON-отчёта
    results = {
        "uploaded_at": datetime.now().isoformat(),
        "group": group_name,
        "files": []
    }

    # 6. Проходим по всем породам
    total_breeds = len(breeds)
    for idx, (breed, sub_breeds) in enumerate(breeds.items(), 1):
        print(f"\n[{idx}/{total_breeds}] Обработка породы: {breed}")

        # Создаём папку для породы
        breed_folder = f"/{group_name}/{breed}"
        yandex.create_folder(breed_folder)

        if sub_breeds:
            # Если есть под-породы — загружаем по одной картинке для каждой
            print(f"  📎 Под-породы: {', '.join(sub_breeds)}")
            for sub_breed in sub_breeds:
                try:
                    # Получаем URL случайной картинки под-породы
                    img_url = dog_api.get_random_image_url(breed, sub_breed)
                    # Скачиваем содержимое
                    img_content = dog_api.download_image_content(img_url)
                    # Формируем имя файла: порода_под-порода_оригинальное_имя
                    original_name = dog_api.extract_filename(img_url)
                    file_name = f"{breed}_{sub_breed}_{original_name}"
                    remote_path = f"{breed_folder}/{file_name}"

                    # Загружаем на Диск
                    file_info = yandex.upload_file(remote_path, img_content)
                    size = file_info.get('size', 0)  # безопасно получаем размер
                    print(f" {sub_breed} → {file_name} ({size} байт)")

                    results["files"].append({
                        "breed": breed,
                        "sub_breed": sub_breed,
                        "file_name": file_name,
                        "remote_path": remote_path,
                        "size": size,
                        "url": img_url
                    })
                except Exception as e:
                    print(f" Ошибка при загрузке {sub_breed}: {e}")
        else:
            # Если нет под-пород — загружаем одну картинку породы
            try:
                img_url = dog_api.get_random_image_url(breed)
                img_content = dog_api.download_image_content(img_url)
                original_name = dog_api.extract_filename(img_url)
                file_name = f"{breed}_{original_name}"
                remote_path = f"{breed_folder}/{file_name}"

                file_info = yandex.upload_file(remote_path, img_content)
                size = file_info.get('size', 0)
                print(f" {file_name} ({size} байт)")  # добавил эмодзи для единообразия

                results["files"].append({
                    "breed": breed,
                    "sub_breed": None,
                    "file_name": file_name,
                    "remote_path": remote_path,
                    "size": size,
                    "url": img_url
                })
            except Exception as e:
                print(f" Ошибка при загрузке {breed}: {e}")

    # 7. Сохраняем JSON-отчёт
    json_filename = f"dog_backup_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # 8. Загружаем JSON-отчёт на Диск
    try:
        with open(json_filename, "rb") as f:
            json_content = f.read()
        remote_json_path = f"/{group_name}/{json_filename}"
        yandex.upload_file(remote_json_path, json_content)
        print(f"\n📄 JSON-отчёт загружен: {remote_json_path}")
    except Exception as e:
        print(f"\n Не удалось загрузить JSON-отчёт: {e}")

    # 9. Удаляем локальный JSON-файл (чтобы не оставлять мусор)
    if os.path.exists(json_filename):
        os.remove(json_filename)
        print("🧹 Локальный JSON-файл удалён")

    print("\n Программа завершена!")


if __name__ == "__main__":
    main()